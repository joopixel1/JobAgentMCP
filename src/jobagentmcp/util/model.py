from dataclasses import dataclass


@dataclass(slots=True)
class Job:
    title: str
    job_url: str

    company: str | None = None
    company_url: str | None = None
    company_industry: str | None = None

    location: str | None = None
    country: str | None = None
    city: str | None = None
    state: str | None = None
    is_remote: bool = False

    description: str | None = None
    job_type: str | None = None
    job_level: str | None = None
    job_function: str | None = None

    interval: str | None = None
    min_amount: float | None = None
    max_amount: float | None = None
    currency: str | None = None
    salary_source: str | None = None

    date_posted: str | None = None
    emails: str | None = None

    created_at: str | None = None


@dataclass(slots=True)
class Crawl:
    id: int | None = None

    # timestamps
    started_at: str | None = None
    finished_at: str | None = None

    # search params
    search_term: str | None = None
    location: str | None = None
    job_type: str | None = None
    results_wanted: int | None = None
    hours_old: int | None = None

    # status
    status: str = "running"  # running | success | failed
    error_message: str | None = None
