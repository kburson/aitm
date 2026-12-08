"""Prove selected setup Git observations against a disposable Linux repository."""

import os
import sys
import zlib
from hashlib import sha1
from pathlib import Path
from shutil import which

import pytest

from aitm_core.store.objects import GitCommandError, GitRuntimeProfile, Repository


@pytest.mark.skipif(sys.platform != "linux", reason="native Linux Git and path bytes")
def test_selected_setup_reads_native_hooks_path_and_raw_head(tmp_path):
    git = which("git")
    assert git is not None
    profile = GitRuntimeProfile(
        executable=Path(git),
        environment={
            "GIT_CONFIG_COUNT": "0",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        },
    )
    default = "refs/heads/trunk"
    checkout = tmp_path / "checkout"
    common = checkout / ".git"
    (common / "refs/heads").mkdir(parents=True)
    (common / "HEAD").write_text(f"ref: {default}\n")
    config = b"[core]\nrepositoryformatversion = 0\nbare = false\n"
    (common / "config").write_bytes(config)

    linked = tmp_path / "linked checkout"
    linked.mkdir()
    private = common / "worktrees" / "linked"
    private.mkdir(parents=True)
    (linked / ".git").write_bytes(b"gitdir: " + os.fsencode(private) + b"\n")
    (private / "commondir").write_bytes(b"../..\n")
    (private / "gitdir").write_bytes(os.fsencode(linked / ".git") + b"\n")
    raw = b"blob 5\0inert"
    oid = sha1(raw).hexdigest()
    object_path = common / "objects" / oid[:2] / oid[2:]
    object_path.parent.mkdir(parents=True)
    object_path.write_bytes(zlib.compress(raw))
    (private / "HEAD").write_text(f"{oid}\n")

    normal = Repository(checkout, default, profile=profile)
    worktree = Repository(linked, default, profile=profile)
    assert normal.hooks_directory() == common / "hooks"
    assert worktree.hooks_directory() == common / "hooks"
    configured = b"custom-\xff hooks "
    (common / "config").write_bytes(config + b'hooksPath = "' + configured + b'"\n')
    assert normal.hooks_directory() == checkout / os.fsdecode(configured)
    assert worktree.hooks_directory() == linked / os.fsdecode(configured)

    # A detached blob distinguishes raw HEAD resolution from commit peeling.
    assert worktree.read_head() == oid
    with pytest.raises(GitCommandError, match="rev-parse"):
        normal.read_head()
