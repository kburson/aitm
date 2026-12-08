"""Qualify exact dashboard Git paths and modes with a local checked-in tree."""

import tempfile
import unittest
from hashlib import sha1
from pathlib import Path
from shutil import which
from zlib import compress

from tools.story_dashboard.evidence import _Git
from tools.story_dashboard.snapshot import GitCheckoutDiscovery


def _seed_story_commit(root: Path, story: Path, payload: bytes) -> str:
    metadata = root / ".git"
    objects = metadata / "objects"
    objects.mkdir(parents=True)
    refs = metadata / "refs/heads"
    refs.mkdir(parents=True)
    (metadata / "HEAD").write_bytes(b"ref: refs/heads/trunk\n")
    (metadata / "config").write_bytes(
        b"[core]\nrepositoryformatversion = 0\nbare = false\n"
    )

    def seed(kind: str, body: bytes) -> bytes:
        content = f"{kind} {len(body)}\0".encode("ascii") + body
        oid = sha1(content)
        folder = objects / oid.hexdigest()[:2]
        folder.mkdir(exist_ok=True)
        (folder / oid.hexdigest()[2:]).write_bytes(compress(content))
        return oid.digest()

    regular = seed("blob", payload)
    symbolic = seed("blob", b"story.md")
    tree = seed(
        "tree", b"120000 other.md\0" + symbolic + b"100644 story.md\0" + regular
    )
    for folder in reversed(story.relative_to(root).parts):
        tree = seed("tree", b"40000 " + folder.encode("ascii") + b"\0" + tree)
    actor = b"Fixture <fixture@example.invalid> 1700000000 +0000"
    commit = seed(
        "commit",
        b"tree "
        + tree.hex().encode("ascii")
        + b"\nauthor "
        + actor
        + b"\ncommitter "
        + actor
        + b"\n\nfixture\n",
    ).hex()
    (refs / "trunk").write_bytes(commit.encode("ascii") + b"\n")
    return commit


class NativeDashboardGitTests(unittest.TestCase):
    def test_selected_runtime_reads_exact_path_mode_and_bytes(self):
        selected = which("git")
        self.assertIsNotNone(selected)
        executable = Path(selected).absolute()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            story = root / ".aitm/stories/006/655"
            story.mkdir(parents=True)
            path = story / "story.md"
            payload = b"exact\x00fixture\r\n"
            path.write_bytes(payload)
            link = story / "other.md"
            link.symlink_to(path.name)
            pin = _seed_story_commit(root, story, payload)

            git = _Git(root, executable=executable)
            entries = git.tree(pin)
            regular = entries[path.relative_to(root).as_posix()]
            symbolic = entries[link.relative_to(root).as_posix()]
            self.assertEqual((regular.mode, symbolic.mode), ("100644", "120000"))
            self.assertEqual(git.read(regular), payload)
            with self.assertRaisesRegex(ValueError, "regular Git blob"):
                git.read(symbolic)
            self.assertTrue(GitCheckoutDiscovery(executable).inside_repo(story))
