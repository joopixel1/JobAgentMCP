from typing import Annotated

import typer
from rich.console import Console

from jobagentmcp.dependency import get_dependencies
from jobagentmcp.service.jobspy import fetch_jobs_from_jobspy
from jobagentmcp.util.helper import non_null, normalize
from jobagentmcp.util.typer_helper import typer_non_empty

app = typer.Typer(help="Fetch jobs from job boards")
console = Console()


@app.callback(invoke_without_command=True)
def fetch(
    ctx: typer.Context,
    role: Annotated[str, typer.Option("--role", help="Job title or keyword to search", callback=typer_non_empty)] = "software engineer",
    location: Annotated[str, typer.Option("--location", help="Job search location", callback=typer_non_empty)] = "remote",
    kind: Annotated[str | None, typer.Option("--kind", help="fulltime, parttime, internship, contract")] = None,
    limit: Annotated[int, typer.Option("--limit", min=1, help="Number of jobs to request")] = 50,
    days: Annotated[int, typer.Option("--days", min=1, help="Only fetch jobs posted within the last N days")] = 1,
    retry: Annotated[int, typer.Option("--retry", min=0, help="Number of times to retry on transient errors")] = 2,
) -> None:
    job_repo = get_dependencies(ctx).job_repo

    crawl_id = non_null(job_repo.create_crawl(search_term=role, location=location, job_type=kind, results_wanted=limit, hours_old=days * 24), "Failed to create crawl")

    try:
        console.print(f"Fetching {role} jobs in {location} from ['linkedin'] (limit={limit})")

        records = fetch_jobs_from_jobspy(search_term=role, location=location, job_type=kind, results_wanted=limit, hours_old=days * 24, max_retries=retry)
        if not records:
            console.print("[yellow]No jobs found.[/yellow]")
            return

        console.print("[cyan]Showing first 2 jobs:[/cyan]")
        for i, job in enumerate(records[:2], start=1):
            console.print(f"\n[bold]Job {i}[/bold]")
            console.print(job)

        console.print("[cyan]Storing jobs in database...[/cyan]")
        stored_count = 0
        store_failed_count = 0
        blocked_skipped_count = 0
        blocked_companies = set(job_repo.list_block())
        for idx, job in enumerate(records, start=1):
            if normalize(job.get("company")) in blocked_companies:
                blocked_skipped_count += 1
                continue

            try:
                job_id = job_repo.create_or_get_job(job)
                if job_id is not None:
                    job_repo.update_crawl_job(crawl_id, job_id)
                    stored_count += 1
            except Exception as exc:
                store_failed_count += 1
                console.print(f"[red]Failed to store job {idx}:[/red] {exc}")

        console.print(f"[green]Fetch complete:[/green] {len(records)} jobs processed, {blocked_skipped_count} blocked skipped, {stored_count} stored, {store_failed_count} failed")
        job_repo.update_crawl_status(crawl_id, status="success")

    except Exception as exc:
        console.print(f"[bold red]Fetch failed:[/bold red] {exc}")
        job_repo.update_crawl_status(crawl_id, status="failed", error_message=str(exc))
        raise typer.Exit(code=1) from None
