from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from importlib import resources
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .constants import DEFAULT_ICON_FILENAME, DEFAULT_PROJECTBODY
from .models import ExportResult, ImportResult
from .paths import ensure_workspace_dirs, metadata_dir, program_dir, safe_project_name


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _default_icon() -> str:
    return resources.files("spike_git_helper.assets").joinpath(DEFAULT_ICON_FILENAME).read_text(encoding="utf-8")


def _default_manifest(project_name: str, code: str) -> dict:
    return {
        "type": "python",
        "appType": "llsp3",
        "autoDelete": False,
        "created": _utc_now(),
        "id": uuid.uuid4().hex[:12],
        "lastsaved": _utc_now(),
        "size": len(code.encode("utf-8")),
        "name": project_name,
        "slotIndex": 0,
        "workspaceX": 120,
        "workspaceY": 120,
        "zoomLevel": 0.5,
        "hardware": {},
        "state": {
            "canvasDrawerOpen": False,
            "playMode": "download",
            "hasMonitors": False,
        },
        "extraFiles": [],
        "lastConnectedHubType": "flipper",
    }


class SpikeProjectStore:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        ensure_workspace_dirs(self.repo_root)

    def list_programs(self) -> list[Path]:
        return sorted(program_dir(self.repo_root).glob("*.py"))

    def import_path(self, source: Path) -> list[ImportResult]:
        source = source.resolve()
        if source.is_dir():
            results: list[ImportResult] = []
            for archive_path in sorted(source.glob("*.llsp3")):
                results.append(self._import_file(archive_path))
            return results
        return [self._import_file(source)]

    def export_project(self, project: str | Path, output_dir: Path) -> ExportResult:
        if isinstance(project, Path):
            code_path = project
        else:
            candidate = Path(project)
            if candidate.suffix == ".py":
                code_path = candidate if candidate.is_absolute() else self.repo_root / candidate
            else:
                code_path = program_dir(self.repo_root) / f"{safe_project_name(project)}.py"
        return self._export_file(code_path.resolve(), output_dir.resolve())

    def export_all(self, output_dir: Path) -> list[ExportResult]:
        return [self._export_file(path, output_dir.resolve()) for path in self.list_programs()]

    def _import_file(self, archive_path: Path) -> ImportResult:
        if archive_path.suffix.lower() != ".llsp3":
            raise ValueError(f"Unsupported file type: {archive_path}")
        with ZipFile(archive_path) as archive:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
            projectbody = json.loads(archive.read("projectbody.json").decode("utf-8"))
            icon = archive.read("icon.svg").decode("utf-8") if "icon.svg" in archive.namelist() else _default_icon()

        project_name = safe_project_name(manifest.get("name") or archive_path.stem)
        code = projectbody.get("main", "")
        code_path = program_dir(self.repo_root) / f"{project_name}.py"
        code_path.write_text(code, encoding="utf-8")

        metadata_path = metadata_dir(self.repo_root, project_name)
        metadata_path.mkdir(parents=True, exist_ok=True)
        (metadata_path / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        (metadata_path / "projectbody.json").write_text(json.dumps(projectbody, indent=2), encoding="utf-8")
        (metadata_path / "icon.svg").write_text(icon, encoding="utf-8")

        return ImportResult(project_name=project_name, code_path=code_path, source_path=archive_path, used_cache=True)

    def _export_file(self, code_path: Path, output_dir: Path) -> ExportResult:
        if not code_path.exists():
            raise FileNotFoundError(f"Program not found: {code_path}")

        project_name = safe_project_name(code_path.stem)
        code = code_path.read_text(encoding="utf-8")
        metadata_path = metadata_dir(self.repo_root, project_name)
        used_cache = metadata_path.exists()

        if used_cache:
            manifest = json.loads((metadata_path / "manifest.json").read_text(encoding="utf-8"))
            projectbody = json.loads((metadata_path / "projectbody.json").read_text(encoding="utf-8"))
            icon = (metadata_path / "icon.svg").read_text(encoding="utf-8")
        else:
            manifest = _default_manifest(project_name, code)
            projectbody = dict(DEFAULT_PROJECTBODY)
            icon = _default_icon()
            metadata_path.mkdir(parents=True, exist_ok=True)

        projectbody["main"] = code
        manifest["name"] = project_name
        manifest["type"] = "python"
        manifest["appType"] = "llsp3"
        manifest["lastsaved"] = _utc_now()
        manifest["size"] = len(code.encode("utf-8"))
        manifest.setdefault("created", _utc_now())
        manifest.setdefault("id", uuid.uuid4().hex[:12])

        (metadata_path / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        (metadata_path / "projectbody.json").write_text(json.dumps(projectbody, indent=2), encoding="utf-8")
        (metadata_path / "icon.svg").write_text(icon, encoding="utf-8")

        output_dir.mkdir(parents=True, exist_ok=True)
        archive_path = output_dir / f"{project_name}.llsp3"
        with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest, separators=(",", ":")))
            archive.writestr("projectbody.json", json.dumps(projectbody, separators=(",", ":")))
            archive.writestr("icon.svg", icon)
        return ExportResult(project_name=project_name, archive_path=archive_path, used_cache=used_cache)
