from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .app import SpikeGitHelperApp
from .gui import launch_gui


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Spike Git Helper")
    parser.add_argument("--repo-root", default=".", help="Path to the project repo root.")

    subparsers = parser.add_subparsers(dest="command")

    import_parser = subparsers.add_parser("import", help="Import a .llsp3 file or a folder of them.")
    import_parser.add_argument("source", help="Path to a .llsp3 file or a folder containing .llsp3 files.")

    export_parser = subparsers.add_parser("export", help="Export one or all programs to .llsp3.")
    export_parser.add_argument("project", nargs="?", help="Project name or path to a .py file.")
    export_parser.add_argument("--all", action="store_true", help="Export all programs.")
    export_parser.add_argument("--output-dir", help="Directory for generated .llsp3 files.")

    pull_parser = subparsers.add_parser("pull", help="Run git pull and export all programs.")
    pull_parser.add_argument("--output-dir", help="Directory for generated .llsp3 files.")

    commit_parser = subparsers.add_parser("commit", help="Commit program changes.")
    commit_parser.add_argument("message", help="Commit message.")

    subparsers.add_parser("push", help="Push committed changes.")
    subparsers.add_parser("status", help="Show git status.")
    subparsers.add_parser("install-hooks", help="Install post-merge and post-checkout hooks.")
    subparsers.add_parser("gui", help="Launch the GUI.")

    return parser


def _print_command(result) -> None:
    print(f"$ {result.command}")
    if result.stdout:
        print(result.stdout.rstrip())
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None or args.command == "gui":
        launch_gui(Path(args.repo_root))
        return 0

    app = SpikeGitHelperApp(Path(args.repo_root))

    if args.command == "import":
        results = app.import_source(Path(args.source))
        for result in results:
            print(f"Imported {result.source_path} -> {result.code_path}")
        return 0

    if args.command == "export":
        output_dir = Path(args.output_dir) if args.output_dir else None
        if args.all:
            results = app.export_all(output_dir)
            for result in results:
                source = "cache" if result.used_cache else "default metadata"
                print(f"Exported {result.project_name} -> {result.archive_path} ({source})")
            return 0
        if not args.project:
            parser.error("export requires a project name/path unless --all is used")
        result = app.export_project(args.project, output_dir)
        source = "cache" if result.used_cache else "default metadata"
        print(f"Exported {result.project_name} -> {result.archive_path} ({source})")
        return 0

    if args.command == "pull":
        output_dir = Path(args.output_dir) if args.output_dir else None
        pull_result, exports = app.git_pull_and_export(output_dir)
        _print_command(pull_result)
        if not pull_result.ok:
            return pull_result.returncode
        for export in exports or []:
            source = "cache" if export.used_cache else "default metadata"
            print(f"Exported {export.project_name} -> {export.archive_path} ({source})")
        return 0

    if args.command == "commit":
        result = app.git_commit(args.message)
        _print_command(result)
        return result.returncode

    if args.command == "push":
        result = app.git_push()
        _print_command(result)
        return result.returncode

    if args.command == "status":
        result = app.git_status()
        _print_command(result)
        return result.returncode

    if args.command == "install-hooks":
        result = app.install_hooks()
        _print_command(result)
        return result.returncode

    parser.error(f"Unknown command: {args.command}")
    return 2
