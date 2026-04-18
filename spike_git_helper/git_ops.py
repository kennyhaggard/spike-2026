from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .models import CommandResult


def is_git_repo(repo_root: Path) -> bool:
    return (repo_root / ".git").exists()


class GitBackend:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()

    def run(self, *args: str) -> CommandResult:
        command = ["git", *args]
        try:
            completed = subprocess.run(
                command,
                cwd=self.repo_root,
                capture_output=True,
                text=True,
                check=False,
            )
        except FileNotFoundError as exc:
            return CommandResult(command=" ".join(command), returncode=127, stderr=str(exc))
        return CommandResult(
            command=" ".join(command),
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )

    def status(self) -> CommandResult:
        return self.run("status", "--short", "--branch")

    def pull(self, branch: str | None = None) -> CommandResult:
        args = ["pull"]
        if branch:
            args.append("origin")
            args.append(branch)
        return self.run(*args)

    def commit(self, message: str) -> CommandResult:
        add_result = self.run("add", "programs", ".gitignore")
        if not add_result.ok:
            return add_result
        return self.run("commit", "-m", message)

    def push(self, branch: str | None = None) -> CommandResult:
        if branch:
            return self.run("push", "origin", branch)
        return self.run("push")

    def install_hooks(self, repo_root: Path, export_dir: Path) -> CommandResult:
        git_dir_result = self.run("rev-parse", "--git-dir")
        if not git_dir_result.ok:
            return git_dir_result
        hooks_dir = (self.repo_root / git_dir_result.stdout.strip()).resolve() / "hooks"
        hooks_dir.mkdir(parents=True, exist_ok=True)
        script = self._hook_script(repo_root, export_dir)
        for hook_name in ("post-merge", "post-checkout"):
            hook_path = hooks_dir / hook_name
            hook_path.write_text(script, encoding="utf-8")
            os.chmod(hook_path, 0o755)
        return CommandResult(command="install hooks", returncode=0, stdout=f"Installed hooks in {hooks_dir}\n")

    def _hook_script(self, repo_root: Path, export_dir: Path) -> str:
        repo = str(repo_root)
        exports = str(export_dir)
        return f"""#!/bin/sh
if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN=python3
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN=python
elif command -v py >/dev/null 2>&1; then
  PYTHON_BIN='py -3'
else
  exit 0
fi
$PYTHON_BIN -m spike_git_helper export --all --repo-root "{repo}" --output-dir "{exports}" >/dev/null 2>&1 || true
"""
