from datetime import UTC, datetime
from typing import Any

from jobagentmcp.db.sqlite_connection_manager import SQLiteConnectionManager
from jobagentmcp.util.helper import blank_to_none, normalize


class JobSQLiteRepository:
    def __init__(self, db: SQLiteConnectionManager) -> None:
        self.db = db

    ####################################################################
    #                   CRAWLS
    ####################################################################
    def create_crawl(
        self,
        search_term: str,
        location: str,
        job_type: str | None = None,
        results_wanted: int = 50,
        hours_old: int = 24,
    ) -> int | None:
        sql = """
        INSERT INTO crawls (
            search_term,
            location,
            job_type,
            results_wanted,
            hours_old,
            status
        ) VALUES (?, ?, ?, ?, ?, ?)
        """

        return self.db.insert_one(
            sql,
            (
                search_term,
                location,
                job_type,
                results_wanted,
                hours_old,
                "running",
            ),
        )

    def update_crawl_status(self, crawl_id: int, status: str, error_message: str | None = None) -> None:
        sql = """
        UPDATE crawls
        SET finished_at = ?, status = ?, error_message = ?
        WHERE id = ?
        """
        finished_at = datetime.now(UTC).isoformat()
        self.db.execute(sql, (finished_at, status, error_message, crawl_id))

    ####################################################################
    #                   JOBS
    ####################################################################
    def create_or_get_job(self, job: dict[str, Any]) -> int | None:
        sql = """
            INSERT INTO jobs (
                title,
                company,
                company_url,
                company_industry,
                job_url,
                location,
                country,
                city,
                state,
                is_remote,
                description,
                job_type,
                job_level,
                job_function,
                interval,
                min_amount,
                max_amount,
                currency,
                salary_source,
                date_posted,
                emails
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(job_url) DO UPDATE SET
                job_url = excluded.job_url
            RETURNING id
            """

        row = self.db.select_one(
            sql,
            (
                job.get("title"),  # required, keep as-is
                job.get("company"),  # required
                blank_to_none(job.get("company_url")),
                blank_to_none(job.get("company_industry")),
                job.get("job_url"),  # required
                blank_to_none(job.get("location")),
                blank_to_none(job.get("country")),
                blank_to_none(job.get("city")),
                blank_to_none(job.get("state")),
                int(bool(job.get("is_remote"))),
                blank_to_none(job.get("description")),
                job.get("job_type"),  # enum, leave as-is
                blank_to_none(job.get("job_level")),
                blank_to_none(job.get("job_function")),
                job.get("interval"),  # enum
                job.get("min_amount"),
                job.get("max_amount"),
                blank_to_none(job.get("currency")),
                job.get("salary_source"),  # enum
                blank_to_none(job.get("date_posted")),
                blank_to_none(job.get("emails")),
            ),
        )

        return int(row["id"]) if row is not None else None

    ####################################################################
    #                   CRAWL_JOBS
    ####################################################################
    def update_crawl_job(self, crawl_id: int, job_id: int) -> None:
        sql = """
        INSERT OR IGNORE INTO crawl_jobs (crawl_id, job_id)
        VALUES (?, ?)
        """
        return self.db.execute(sql, (crawl_id, job_id))

    ####################################################################
    #                   BLOCKS
    ####################################################################
    def create_block(self, company: str) -> int | None:
        return self.db.insert_one(
            "INSERT INTO blocks (company) VALUES (?)",
            (normalize(company),),
        )

    def list_block(self) -> list[str]:
        rows = self.db.select_all("SELECT company FROM blocks ORDER BY company ASC")
        return [str(row["company"]) for row in rows]

    def delete_block(self, company: str) -> int:
        return self.db.delete_one(
            "DELETE FROM blocks WHERE lower(trim(company)) = lower(trim(?))",
            (company,),
        )

    def clear_block(self) -> int:
        return self.db.delete_all("DELETE FROM blocks")
