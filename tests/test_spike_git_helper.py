from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from spike_git_helper.app import SpikeGitHelperApp


SAMPLE_CODE = """from hub import light_matrix, port, motion_sensor
import motor
import motor_pair
import runloop
import color_sensor
import color

runloop.run(lambda: None)
"""


def build_sample_archive(path: Path, name: str = "Blue_3", icon: str = "<svg></svg>") -> None:
    manifest = {
        "type": "python",
        "appType": "llsp3",
        "autoDelete": False,
        "created": "2026-01-11T21:13:04.774Z",
        "id": "BLM4TpGhDvHC",
        "lastsaved": "2026-01-21T00:57:56.235Z",
        "size": 2768,
        "name": name,
        "slotIndex": 3,
        "workspaceX": 120,
        "workspaceY": 120,
        "zoomLevel": 0.5,
        "hardware": {"python": {"id": "12345"}},
        "state": {"playMode": "download"},
        "extraFiles": [],
        "lastConnectedHubType": "flipper",
    }
    projectbody = {"main": SAMPLE_CODE}
    with ZipFile(path, "w") as archive:
        archive.writestr("manifest.json", json.dumps(manifest))
        archive.writestr("projectbody.json", json.dumps(projectbody))
        archive.writestr("icon.svg", icon)


class SpikeGitHelperTests(unittest.TestCase):
    def test_import_extracts_python_and_caches_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            archive_path = repo_root / "Blue_3.llsp3"
            build_sample_archive(archive_path)

            app = SpikeGitHelperApp(repo_root)
            results = app.import_source(archive_path)

            self.assertEqual(len(results), 1)
            code_path = repo_root / "programs" / "Blue_3.py"
            self.assertTrue(code_path.exists())
            self.assertEqual(code_path.read_text(encoding="utf-8"), SAMPLE_CODE)
            self.assertTrue((repo_root / ".spike_git_helper" / "cache" / "Blue_3" / "manifest.json").exists())

    def test_export_reuses_local_cache(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            archive_path = repo_root / "Blue_3.llsp3"
            build_sample_archive(archive_path, icon="<svg>cached</svg>")

            app = SpikeGitHelperApp(repo_root)
            app.import_source(archive_path)
            program_path = repo_root / "programs" / "Blue_3.py"
            program_path.write_text("print('updated')\n", encoding="utf-8")

            result = app.export_project("Blue_3")
            with ZipFile(result.archive_path) as archive:
                manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
                projectbody = json.loads(archive.read("projectbody.json").decode("utf-8"))
                icon = archive.read("icon.svg").decode("utf-8")

            self.assertTrue(result.used_cache)
            self.assertEqual(manifest["id"], "BLM4TpGhDvHC")
            self.assertEqual(projectbody["main"], "print('updated')\n")
            self.assertEqual(icon, "<svg>cached</svg>")

    def test_export_generates_defaults_without_cache(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            program_dir = repo_root / "programs"
            program_dir.mkdir()
            (program_dir / "FreshBot.py").write_text("print('fresh')\n", encoding="utf-8")

            app = SpikeGitHelperApp(repo_root)
            result = app.export_project("FreshBot")

            self.assertFalse(result.used_cache)
            with ZipFile(result.archive_path) as archive:
                manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
                projectbody = json.loads(archive.read("projectbody.json").decode("utf-8"))
                icon = archive.read("icon.svg").decode("utf-8")

            self.assertEqual(manifest["name"], "FreshBot")
            self.assertEqual(projectbody["main"], "print('fresh')\n")
            self.assertIn("<svg", icon)

    def test_install_hooks_writes_git_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            subprocess.run(["git", "init"], cwd=repo_root, check=True, capture_output=True, text=True)

            app = SpikeGitHelperApp(repo_root)
            result = app.install_hooks()

            self.assertTrue(result.ok)
            self.assertTrue((repo_root / ".git" / "hooks" / "post-merge").exists())
            self.assertTrue((repo_root / ".git" / "hooks" / "post-checkout").exists())


if __name__ == "__main__":
    unittest.main()
