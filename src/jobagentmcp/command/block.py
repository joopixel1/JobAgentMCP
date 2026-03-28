from typing import Annotated

import typer
from rich.console import Console

from jobagentmcp.dependency import get_dependencies
from jobagentmcp.util.typer_helper import typer_non_empty

app = typer.Typer(help="Manage blocked companies")
console = Console()


@app.command("add")
def add(
    ctx: typer.Context,
    company: Annotated[str, typer.Argument(help="Company name to block", callback=typer_non_empty)],
) -> None:
    job_repo = get_dependencies(ctx).job_repo

    created = job_repo.create_block(company)
    if created:
        console.print(f"[green]Blocked company:[/green] {company}")
    else:
        console.print(f"[yellow]Company already blocked:[/yellow] {company}")


@app.command("remove")
def remove(
    ctx: typer.Context,
    company: Annotated[str, typer.Argument(help="Company name to unblock")],
) -> None:
    job_repo = get_dependencies(ctx).job_repo

    deleted = job_repo.delete_block(company)
    if deleted:
        console.print(f"[green]Unblocked company:[/green] {company}")
    else:
        console.print(f"[yellow]Company was not blocked:[/yellow] {company}")


@app.command("list")
def list_companies(ctx: typer.Context) -> None:
    job_repo = get_dependencies(ctx).job_repo

    blocks = job_repo.list_block()
    if not blocks:
        console.print("[yellow]No blocked companies.[/yellow]")
        return

    console.print(f"[cyan]Blocked companies ({len(blocks)}):[/cyan]")
    for company in blocks:
        console.print(f"- {company}")


@app.command("clear")
def clear_companies(ctx: typer.Context) -> None:
    job_repo = get_dependencies(ctx).job_repo

    removed_count = job_repo.clear_block()
    console.print(f"[green]Cleared blocklist.[/green] Removed {removed_count} compan{'y' if removed_count == 1 else 'ies'}.")
