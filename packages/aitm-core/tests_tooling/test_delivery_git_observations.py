"""Qualify the selected native managed-delivery read contracts offline."""

import os
import sys
from hashlib import sha1
from pathlib import Path
from shutil import which
from zlib import compress

import pytest

from aitm_core.store.objects import GitCommandError, GitRuntimeProfile, Repository


def _seed_ref(metadata, ref, message, *, bare=False):
    def write_object(kind, content):
        raw = f"{kind} {len(content)}\0".encode() + content
        oid = sha1(raw).hexdigest()
        path = metadata / "objects" / oid[:2] / oid[2:]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(compress(raw))
        return oid

    tree = write_object("tree", b"")
    actor = "Fixture <fixture@example.invalid> 1700000000 +0000"
    headers = f"tree {tree}\nauthor {actor}\ncommitter {actor}\n\n"
    oid = write_object("commit", headers.encode() + message + b"\n")
    branch = metadata / ref
    branch.parent.mkdir(parents=True)
    branch.write_text(f"{oid}\n")
    (metadata / "HEAD").write_text(f"ref: {ref}\n")
    (metadata / "config").write_text(
        f"[core]\nrepositoryformatversion = 0\nbare = {str(bare).lower()}\n"
    )
    return oid


@pytest.mark.skipif(sys.platform != "linux", reason="native Linux Git and path bytes")
def test_selected_delivery_reads_exact_file_remote_and_clone_common_path(
    tmp_path, monkeypatch
):
    executable = which("git")
    assert executable is not None
    ref = "refs/heads/planning"
    common = tmp_path / "clone\ncommon with trailing space "
    _seed_ref(common, ref, b"inert checkout fixture")
    linked = tmp_path / "linked checkout"
    linked.mkdir()
    private = common / "worktrees" / "linked"
    private.mkdir(parents=True)
    (linked / ".git").write_bytes(b"gitdir: " + os.fsencode(private) + b"\n")
    (private / "commondir").write_bytes(b"../..\n")
    (private / "gitdir").write_bytes(os.fsencode(linked / ".git") + b"\n")
    (private / "HEAD").write_text(f"ref: {ref}\n")

    remote = tmp_path / "literal file remote.git"
    current = _seed_ref(remote, ref, b"inert remote fixture", bare=True)

    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "ssh")
    profile = GitRuntimeProfile(
        executable=Path(executable),
        environment={
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_CONFIG_COUNT": "0",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
        },
    )
    repo = Repository(linked, ref, profile=profile)
    assert repo.common_directory() == common.resolve()
    assert (
        repo.common_directory(strip_whitespace=True)
        == common.with_name(common.name.rstrip()).resolve()
    )
    assert (
        repo.read_remote_ref_records(remote.as_uri(), ref)
        == f"{current}\t{ref}\n".encode()
    )
    with pytest.raises(GitCommandError, match="ls-remote"):
        repo.read_remote_ref_records(remote.as_uri(), "refs/heads/missing")
