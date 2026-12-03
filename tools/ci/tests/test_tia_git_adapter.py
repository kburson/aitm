"""Integration coverage for the native TIA Git process adapter."""

import shutil
import sys
import zlib
from hashlib import sha1
from pathlib import Path

import pytest
from tia import snapshot
from tia_git_fixture import TiaRepository, guard_processes


def test_native_tia_git_adapter_reads_one_seeded_endpoint(tmp_path):
    search_path = "/usr/bin" if sys.platform == "darwin" else None
    git = shutil.which("git", path=search_path)
    assert git is not None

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

    reader = snapshot.GitReader(tmp_path, "hosted", executable=Path(git).absolute())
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


def test_tia_git_adapter_reads_raw_index_paths_through_selected_offline_runtime(
    tmp_path, monkeypatch, request
):
    request.addfinalizer(guard_processes())
    repo = TiaRepository(tmp_path, monkeypatch)
    parent = repo.commit()
    path = b"not-utf8-\xff\t\n"
    repo.add_blob(path, b"staged\0bytes")
    monkeypatch.setenv("GIT_DIR", "/fixture/untrusted")
    monkeypatch.setenv("GIT_EXTERNAL_DIFF", "/fixture/untrusted-diff")

    nested = repo.root / "nested"
    nested.mkdir()

    def discover(root, command, env, data=None):
        if root == nested:
            assert command[-1] in ("--version", "--show-toplevel")
        else:
            assert root == repo.root
        return repo.run(repo.root, command, env, data)

    monkeypatch.setattr(snapshot.GitReader, "_run_git", staticmethod(discover))
    reader = snapshot.GitReader(
        nested, "local", executable=repo.executable, discover_root=True
    )
    assert reader.root == repo.root
    assert reader.peel_commit(parent) == parent
    assert reader.origin_url() == ""
    head, _ = reader.commit(reader.head_oid())
    (entry,) = entries = reader.index_entries()

    assert head.commit == parent
    assert entry.path == path
    assert reader.read_blob(entry) == b"staged\0bytes"
    assert reader.index_changes(head, (), entries, reject_intent=True) == (
        snapshot.Change("A", None, entry),
    )


def test_tia_git_adapter_refuses_selected_runtime_without_offline_profile(
    tmp_path, monkeypatch, request
):
    request.addfinalizer(guard_processes())
    repo = TiaRepository(tmp_path, monkeypatch)

    with pytest.raises(snapshot.SnapshotUncertain, match="unsupported_profile"):
        snapshot.GitReader(repo.root, "local", executable=repo.legacy_executable)
