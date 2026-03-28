from jobagentmcp.db.sqlite_connection_manager import SQLiteConnectionManager

SCHEMA_SQL = """
-- ======================================================
-- JOBS TABLE
-- Stores all discovered job postings
-- ======================================================
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_url TEXT NOT NULL CHECK (length(trim(job_url)) > 0) UNIQUE,   -- unique identifier (used for deduplication)

    -- core job info
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    company TEXT NOT NULL CHECK (length(trim(company)) > 0),
    company_url TEXT CHECK (company_url IS NULL OR length(trim(company_url)) > 0),
    company_industry TEXT CHECK (company_industry IS NULL OR length(trim(company_industry)) > 0),


    -- location
    location TEXT CHECK (location IS NULL OR length(trim(location)) > 0),
    country TEXT CHECK (country IS NULL OR length(trim(country)) > 0),
    city TEXT CHECK (city IS NULL OR length(trim(city)) > 0),
    state TEXT CHECK (state IS NULL OR length(trim(state)) > 0),
    is_remote INTEGER CHECK (is_remote IN (0, 1)),

    -- content
    description TEXT CHECK (description IS NULL OR length(trim(description)) > 0),
    job_type TEXT CHECK (job_type IS NULL OR job_type IN ('fulltime', 'parttime', 'internship', 'contract')),
    job_level TEXT CHECK (job_level IS NULL OR length(trim(job_level)) > 0),
    job_function TEXT CHECK (job_function IS NULL OR length(trim(job_function)) > 0),

    -- compensation
    interval TEXT CHECK (interval IS NULL OR interval IN ('yearly', 'monthly', 'hourly')),  -- yearly, monthly, hourly, etc.
    min_amount REAL,
    max_amount REAL,
    currency TEXT CHECK (currency IS NULL OR length(trim(currency)) > 0),
    salary_source TEXT CHECK (salary_source IS NULL OR salary_source IN ('direct_data', 'description')),

    -- metadata
    date_posted TEXT CHECK (date_posted IS NULL OR length(trim(date_posted)) > 0),
    emails TEXT CHECK (emails IS NULL OR length(trim(emails)) > 0),  -- comma-separated list of contact emails

    -- system timestamps
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ======================================================
-- CRAWLS TABLE
-- Tracks each discovery run
-- ======================================================
CREATE TABLE IF NOT EXISTS crawls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TEXT,

    -- search parameters
    search_term TEXT NOT NULL CHECK (length(trim(search_term)) > 0),
    location TEXT NOT NULL CHECK (length(trim(location)) > 0),
    job_type TEXT CHECK (job_type IS NULL OR job_type IN ('fulltime', 'parttime', 'internship', 'contract')),
    results_wanted INTEGER,
    hours_old INTEGER,

    -- status tracking
    status TEXT NOT NULL CHECK (status IN ('running', 'success', 'failed')),
    error_message TEXT
);

-- ======================================================
-- CRAWL_JOBS TABLE (many-to-many)
-- Maps jobs to crawls
-- ======================================================
CREATE TABLE IF NOT EXISTS crawl_jobs (
    crawl_id INTEGER NOT NULL,
    job_id INTEGER NOT NULL,

    PRIMARY KEY (crawl_id, job_id),

    FOREIGN KEY (crawl_id) REFERENCES crawls(id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_crawl_jobs_crawl_id ON crawl_jobs(crawl_id);
CREATE INDEX IF NOT EXISTS idx_crawl_jobs_job_id ON crawl_jobs(job_id);

-- ======================================================
-- BLOCKS TABLE
-- Persistent company blocklist
-- ======================================================
CREATE TABLE IF NOT EXISTS blocks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL CHECK (length(trim(company)) > 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_blocks_company_normalized ON blocks(lower(trim(company))); -- ensure uniqueness on normalized company name in blocks

"""


def init_schema(db: SQLiteConnectionManager) -> None:
    """Initialize the database schema."""
    db.execute_script(SCHEMA_SQL)
