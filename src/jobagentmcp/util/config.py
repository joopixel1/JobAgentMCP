from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_data_dir

from jobagentmcp.util.constant import APP_NAME


@dataclass(frozen=True)
class AppConfig:
    data_path: Path
    db_path: Path


def bootstrap_app_config() -> AppConfig:
    data_path = bootstrap_data_path()
    db_path = bootstrap_db_path(data_path)

    return AppConfig(data_path=data_path, db_path=db_path)


def bootstrap_data_path() -> Path:
    path = Path(user_data_dir(APP_NAME))
    path.mkdir(parents=True, exist_ok=True)
    return path


def bootstrap_db_path(data_path: Path) -> Path:
    path = data_path / "db" / "jobagentmcp.db"
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return path
