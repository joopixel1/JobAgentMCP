from jobagentmcp.db.sqlite_connection_manager import SQLiteConnectionManager

SCHEMA_SQL = """
-- ======================================================
-- JOBS TABLE
-- Stores all discovered job postings
-- ======================================================
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_url TEXT NOT NULL UNIQUE,   -- unique identifier (used for deduplication)
    
    -- core job info
    title TEXT NOT NULL,
    company TEXT,
    company_url TEXT,
    company_industry TEXT,


    -- location (flattened)
    location TEXT,
    country TEXT,
    city TEXT,
    state TEXT,
    is_remote INTEGER CHECK (is_remote IN (0, 1)),

    -- content
    description TEXT,
    job_type TEXT,  -- fulltime, parttime, internship, contract
    job_level TEXT, -- linkedin specific
    job_function TEXT,

    -- compensation
    interval TEXT,  -- yearly, monthly, hourly, etc.
    min_amount REAL,
    max_amount REAL,
    currency TEXT,
    salary_source TEXT, -- direct_data | description

    -- metadata
    date_posted TEXT,
    emails TEXT, 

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
    search_term TEXT,
    location TEXT,
    job_type TEXT,  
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

-- ======================================================
-- JOB_APPS TABLE
-- Tracks applications made to jobs
-- ======================================================
CREATE TABLE IF NOT EXISTS job_apps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    job_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('applied', 'saved', 'rejected', 'interviewing')),
    applied_at TEXT,
    notes TEXT,

    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
);
-- ======================================================
-- INDEXES
-- ======================================================
CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company);
CREATE INDEX IF NOT EXISTS idx_jobs_title ON jobs(title);
CREATE INDEX IF NOT EXISTS idx_jobs_date_posted ON jobs(date_posted);

CREATE INDEX IF NOT EXISTS idx_crawl_jobs_crawl_id ON crawl_jobs(crawl_id);
CREATE INDEX IF NOT EXISTS idx_crawl_jobs_job_id ON crawl_jobs(job_id);

CREATE INDEX IF NOT EXISTS idx_job_apps_job_id ON job_apps(job_id);
"""


def init_schema(db: SQLiteConnectionManager) -> None:
    """Initialize the database schema."""
    db.execute_script(SCHEMA_SQL)
