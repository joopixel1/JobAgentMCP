import logging
import time
from typing import Any, cast

from jobspy import scrape_jobs  # type: ignore[import-not-found]

log = logging.getLogger(__name__)


def _scrape_with_retry(kwargs: dict[str, Any], max_retries: int = 2, backoff: float = 5.0) -> list[dict[str, Any]]:
    """Call jobspy.scrape_jobs with a simple exponential backoff retry strategy."""
    for attempt in range(max_retries + 1):
        try:
            return cast(list[dict[str, Any]], scrape_jobs(**kwargs).to_dict(orient="records"))
        except Exception as exc:
            msg = str(exc).lower()
            transient = any(token in msg for token in ("timeout", "429", "proxy", "connection", "reset", "refused", "rate limit"))
            if attempt < max_retries and transient:
                wait = backoff * (attempt + 1)
                log.warning("JobSpy transient error on attempt %d/%d, sleeping %.1fs: %s", attempt + 1, max_retries, wait, exc)
                time.sleep(wait)
                continue
            log.error("JobSpy scrape failed (attempt %d/%d): %s", attempt + 1, max_retries, exc)
            raise

    return []  # Unreachable, but satisfies type checker


def fetch_jobs_from_jobspy(search_term: str, location: str, job_type: str | None = None, results_wanted: int = 50, hours_old: int = 24, max_retries: int = 2) -> list[dict[str, Any]]:
    """Fetch and normalize jobs from python-jobspy."""
    kwargs: dict[str, Any] = {
        "site_name": ["linkedin"],
        "search_term": search_term,
        "location": location,
        "job_type": job_type,
        "results_wanted": results_wanted,
        "hours_old": hours_old,
    }

    return _scrape_with_retry(kwargs, max_retries=max_retries)
