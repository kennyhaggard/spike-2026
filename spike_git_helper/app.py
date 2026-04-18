from __future__ import annotations

from pathlib import Path

from .config import load_config, save_config
from .git_ops import GitBackend
from .models import CommandResult, ExportResult, ImportResult
from .paths import default_export_dir, ensure_workspace_dirs
from .spike_io import SpikeProjectStore


class SpikeGitHelperApp:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        ensure_workspace_dirs(self.repo_root)
        self.store = SpikeProjectStore(self.repo_root)
        self.git = GitBackend(self.repo_root)
        self.config = load_config(self.repo_root)

    def set_export_dir(self, export_dir: Path) -> None:
        self.config.export_dir = str(export_dir)
        save_config(self.repo_root, self.config)

    def set_branch(self, branch: str) -> None:
        self.config.branch = branch
        save_config(self.repo_root, self.config)

    def export_dir(self) -> Path:
        return self.config.resolved_export_dir(self.repo_root, default_export_dir(self.repo_root))

    def list_programs(self) -> list[Path]:
        return self.store.list_programs()

    def import_source(self, source: Path) -> list[ImportResult]:
        results = self.store.import_path(source)
        return results

    def export_project(self, project: str | Path, output_dir: Path | None = None) -> ExportResult:
        destination = output_dir or self.export_dir()
        if output_dir:
            self.set_export_dir(output_dir)
        return self.store.export_project(project, destination)

    def export_all(self, output_dir: Path | None = None) -> list[ExportResult]:
        destination = output_dir or self.export_dir()
        if output_dir:
            self.set_export_dir(output_dir)
        return self.store.export_all(destination)

    def git_status(self) -> CommandResult:
        return self.git.status()

    def git_pull_and_export(self, output_dir: Path | None = None) -> tuple[CommandResult, list[ExportResult] | None]:
        destination = output_dir or self.export_dir()
        if output_dir:
            self.set_export_dir(output_dir)
        pull_result = self.git.pull(self.config.branch)
        if not pull_result.ok:
            return pull_result, None
        return pull_result, self.store.export_all(destination)

    def git_commit(self, message: str) -> CommandResult:
        return self.git.commit(message)

    def git_push(self) -> CommandResult:
        return self.git.push(self.config.branch)

    def install_hooks(self) -> CommandResult:
        result = self.git.install_hooks(self.repo_root, self.export_dir())
        if result.ok:
            self.config.hooks_installed = True
            save_config(self.repo_root, self.config)
        return result
