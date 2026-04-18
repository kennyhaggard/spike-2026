from __future__ import annotations

import re
from pathlib import Path

from .constants import APP_DIR_NAME, CACHE_DIR_NAME, CONFIG_FILE_NAME, EXPORTS_DIR_NAME, PROGRAMS_DIR_NAME


def safe_project_name(raw_name: str) -> str:
    cleaned = raw_name.strip()
    cleaned = re.sub(r"[\\/:*?\"<>|]+", "_", cleaned)
    cleaned = re.sub(r"\s+", "_", cleaned)
    cleaned = cleaned.strip("._")
    return cleaned or "spike_project"


def app_dir(repo_root: Path) -> Path:
    return repo_root / APP_DIR_NAME


def cache_dir(repo_root: Path) -> Path:
    return app_dir(repo_root) / CACHE_DIR_NAME


def program_dir(repo_root: Path) -> Path:
    return repo_root / PROGRAMS_DIR_NAME


def config_path(repo_root: Path) -> Path:
    return app_dir(repo_root) / CONFIG_FILE_NAME


def default_export_dir(repo_root: Path) -> Path:
    return app_dir(repo_root) / EXPORTS_DIR_NAME


def metadata_dir(repo_root: Path, project_name: str) -> Path:
    return cache_dir(repo_root) / safe_project_name(project_name)


def ensure_workspace_dirs(repo_root: Path) -> None:
    app_dir(repo_root).mkdir(parents=True, exist_ok=True)
    cache_dir(repo_root).mkdir(parents=True, exist_ok=True)
    default_export_dir(repo_root).mkdir(parents=True, exist_ok=True)
    program_dir(repo_root).mkdir(parents=True, exist_ok=True)
