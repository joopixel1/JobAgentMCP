from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_data_dir

from jobagentmcp.util.constant import APP_NAME


@dataclass(frozen=True)
class AppConfig:
    data_dir: Path


def bootstrap_app_config() -> AppConfig:
    data_dir = bootstrap_data_dir()

    return AppConfig(data_dir=data_dir)


def bootstrap_data_dir() -> Path:
    path = Path(user_data_dir(APP_NAME))
    path.mkdir(parents=True, exist_ok=True)
    return path
