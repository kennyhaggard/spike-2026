from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ImportResult:
    project_name: str
    code_path: Path
    source_path: Path
    used_cache: bool = False


@dataclass
class ExportResult:
    project_name: str
    archive_path: Path
    used_cache: bool


@dataclass
class CommandResult:
    command: str
    returncode: int
    stdout: str = ""
    stderr: str = ""

    @property
    def ok(self) -> bool:
        return self.returncode == 0


@dataclass
class WorkspaceConfig:
    export_dir: str | None = None
    branch: str = "main"
    hooks_installed: bool = False

    def resolved_export_dir(self, repo_root: Path, default_export_dir: Path) -> Path:
        if not self.export_dir:
            return default_export_dir
        export_path = Path(self.export_dir)
        if not export_path.is_absolute():
            export_path = repo_root / export_path
        return export_path


@dataclass
class ActionSummary:
    message: str
    details: list[str] = field(default_factory=list)
