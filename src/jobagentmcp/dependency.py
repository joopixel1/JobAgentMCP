from dataclasses import dataclass

import typer

from jobagentmcp.db.schema import init_schema
from jobagentmcp.db.sqlite_connection_manager import SQLiteConnectionManager
from jobagentmcp.repository.job_sqlite_repository import JobSQLiteRepository
from jobagentmcp.util.config import AppConfig, bootstrap_app_config


@dataclass(frozen=True)
class AppDependency:
    app_config: AppConfig
    db: SQLiteConnectionManager
    job_repo: JobSQLiteRepository


def get_dependencies(ctx: typer.Context) -> AppDependency:
    deps = ctx.obj
    if not isinstance(deps, AppDependency):
        raise RuntimeError("App dependencies not initialized.")
    return deps


def bootstrap_dependencies() -> AppDependency:
    app_config = bootstrap_app_config()

    db_path = app_config.data_dir / "jobagent.db"
    db = SQLiteConnectionManager(db_path)
    init_schema(db)

    job_repo = JobSQLiteRepository(db)

    return AppDependency(app_config=app_config, db=db, job_repo=job_repo)
