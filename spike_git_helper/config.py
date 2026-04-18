from __future__ import annotations

import json
from pathlib import Path

from .constants import DEFAULT_BRANCH
from .models import WorkspaceConfig
from .paths import config_path, ensure_workspace_dirs


def load_config(repo_root: Path) -> WorkspaceConfig:
    path = config_path(repo_root)
    if not path.exists():
        return WorkspaceConfig(branch=DEFAULT_BRANCH)
    data = json.loads(path.read_text(encoding="utf-8"))
    return WorkspaceConfig(
        export_dir=data.get("export_dir"),
        branch=data.get("branch", DEFAULT_BRANCH),
        hooks_installed=bool(data.get("hooks_installed", False)),
    )


def save_config(repo_root: Path, config: WorkspaceConfig) -> None:
    ensure_workspace_dirs(repo_root)
    path = config_path(repo_root)
    payload = {
        "export_dir": config.export_dir,
        "branch": config.branch,
        "hooks_installed": config.hooks_installed,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
