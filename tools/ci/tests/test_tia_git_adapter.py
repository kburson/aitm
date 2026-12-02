"""Integration coverage for the native TIA Git process adapter."""

import shutil
import sys
import zlib
from hashlib import sha1
from pathlib import Path

import pytest
from tia import snapshot


def test_native_tia_git_adapter_reads_one_seeded_endpoint(tmp_path, monkeypatch):
    search_path = "/usr/bin" if sys.platform == "darwin" else None
    git = shutil.which("git", path=search_path)
    assert git is not None
    monkeypatch.setenv("PATH", str(Path(git).parent))

    metadata = tmp_path / ".git"
    objects = metadata / "objects"
    objects.mkdir(parents=True)
    (metadata / "refs/heads").mkdir(parents=True)
    (metadata / "HEAD").write_bytes(b"ref: refs/heads/trunk\n")
    (metadata / "config").write_bytes(
        b"[core]\n    repositoryformatversion = 0\n    bare = false\n"
    )

    def seed(kind, body):
        content = f"{kind} {len(body)}\0".encode() + body
        oid = sha1(content).hexdigest()
        folder = objects / oid[:2]
        folder.mkdir(exist_ok=True)
        (folder / oid[2:]).write_bytes(zlib.compress(content))
        return oid

    expected = b"native TIA pipe boundary\n"
    blob = seed("blob", expected)
    old_tree = seed("tree", b"")
    tree = seed("tree", b"100644 tracked.txt\0" + bytes.fromhex(blob))
    actor = b"Fixture <fixture@example.test> 1795622400 +0000"
    authors = b"author " + actor + b"\ncommitter " + actor + b"\n\nfixture\n"
    base = seed("commit", f"tree {old_tree}\n".encode() + authors)
    commit = seed("commit", f"tree {tree}\nparent {base}\n".encode() + authors)
    (metadata / "refs/heads/trunk").write_bytes(commit.encode() + b"\n")

    try:
        reader = snapshot._Git(tmp_path, "hosted")
    except snapshot.SnapshotUncertain as error:
        if error.reason != "unsupported_profile":
            raise
        pytest.skip("installed Git lacks the mandatory TIA offline profile")
    assert reader.profile.object_format == "sha1"
    endpoint, parents = reader.commit(commit)
    assert endpoint == snapshot.GitEndpoint(commit, tree)
    assert parents == (base,)
    entries = reader.tree_entries(endpoint.tree)
    assert entries == (snapshot.Entry(b"tracked.txt", "100644", blob),)
    reader.require_blobs(entries)
    assert reader.read_blob(entries[0]) == expected
    assert reader.tree_changes(
        snapshot.GitEndpoint(base, old_tree), endpoint, (), entries
    ) == (snapshot.Change("A", None, entries[0]),)
