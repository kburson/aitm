"""Qualify exact dashboard Git paths and modes with a local checked-in tree."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from shutil import which

from tools.story_dashboard.evidence import _Git
from tools.story_dashboard.snapshot import GitCheckoutDiscovery


class NativeDashboardGitTests(unittest.TestCase):
    def test_selected_runtime_reads_exact_path_mode_and_bytes(self):
        selected = which("git")
        self.assertIsNotNone(selected)
        executable = Path(selected).absolute()
        env = {
            "PATH": os.defpath,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            command = [str(executable), "-c", "maintenance.auto=false"]
            subprocess.run([*command, "init", "-q"], cwd=root, env=env, check=True)
            story = root / ".aitm/stories/006/655"
            story.mkdir(parents=True)
            path = story / "story.md"
            payload = b"exact\x00fixture\r\n"
            path.write_bytes(payload)
            link = story / "other.md"
            link.symlink_to(path.name)
            subprocess.run([*command, "add", ".aitm"], cwd=root, env=env, check=True)
            subprocess.run(
                [*command, "commit", "-qm", "fixture"], cwd=root, env=env, check=True
            )
            metadata = root / ".git"
            ref = (metadata / "HEAD").read_text().removeprefix("ref: ").strip()
            pin = (metadata / ref).read_text().strip()

            git = _Git(root, executable=executable)
            entries = git.tree(pin)
            regular = entries[path.relative_to(root).as_posix()]
            symbolic = entries[link.relative_to(root).as_posix()]
            self.assertEqual((regular.mode, symbolic.mode), ("100644", "120000"))
            self.assertEqual(git.read(regular), payload)
            with self.assertRaisesRegex(ValueError, "regular Git blob"):
                git.read(symbolic)
            self.assertTrue(GitCheckoutDiscovery(executable).inside_repo(story))
