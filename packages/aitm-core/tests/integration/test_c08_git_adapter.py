"""Check installed Git's pinned read and linked-checkout contracts."""

from hashlib import sha1
from os import fsencode
from pathlib import Path
from shutil import which
from struct import pack
from zlib import compress

import pytest

from aitm_core.store.objects import GitCommandError, GitRuntimeProfile, Repository
from aitm_core.store.refs import GitRefAdapter, RefIdentity, RefUpdate, Worktree
from tests.support.c07 import PLANNING


def seed_git_directory(root):
    common = root / ".git"
    branches = common / "refs/heads"
    branches.mkdir(parents=True)
    (common / "HEAD").write_text("ref: refs/heads/trunk\n")
    (common / "config").write_text(
        "[core]\nrepositoryformatversion = 0\nbare = false\n"
        "[user]\nname = Adapter fixture\nemail = fixture@example.invalid\n"
    )

    return common, branches


def _seed_linked_checkout(common: Path, linked: Path) -> Path:
    """Bind a fixture checkout to the common repository without launching Git."""
    linked.mkdir()
    metadata = common / "worktrees" / "linked"
    metadata.mkdir(parents=True)
    (linked / ".git").write_bytes(b"gitdir: " + fsencode(metadata) + b"\n")
    (metadata / "commondir").write_bytes(b"../..\n")
    (metadata / "gitdir").write_bytes(fsencode(linked / ".git") + b"\n")
    (metadata / "HEAD").write_text(f"ref: {PLANNING}\n")
    return metadata


def object_id(common, kind, body):
    payload = f"{kind} {len(body)}\0".encode() + body
    digest = sha1(payload).hexdigest()
    path = common / "objects" / digest[:2] / digest[2:]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(compress(payload))
    return digest


def commit(common, content, parent=None):
    blob = object_id(common, "blob", content)
    tree = object_id(common, "tree", b"100644 author.txt\0" + bytes.fromhex(blob))
    parents = f"parent {parent}\n" if parent else ""
    identity = "Adapter fixture <fixture@example.invalid> 1700000000 +0000"
    revision = object_id(
        common,
        "commit",
        (
            f"tree {tree}\n{parents}author {identity}\ncommitter {identity}\n"
            "\nFixture snapshot\n"
        ).encode(),
    )
    return revision, tree


def test_git_ref_transaction_preserves_linked_checkout_index_and_dirty_file(tmp_path):
    root = tmp_path / "repo\nwith linked checkout"
    common, branches = seed_git_directory(root)
    before, _ = commit(common, b"accepted bytes\n")
    after, _ = commit(common, b"new shared bytes\n", before)
    stale, _ = commit(common, b"stale alternative\n", before)
    (branches / "trunk").write_text(f"{before}\n")
    target = branches / "records"
    target.write_text(f"{before}\n")

    executable = which("git")
    assert executable is not None
    linked = tmp_path.resolve() / "linked with spaces"
    metadata = _seed_linked_checkout(common, linked)
    tracked = linked / "author.txt"
    content = b"accepted bytes\n"
    tracked.write_bytes(content)
    name = b"author.txt"
    blob = sha1(f"blob {len(content)}\0".encode("ascii") + content).digest()
    # Git index v2, one stage-zero entry with unset filesystem stat fields.
    stat_fields = (0, 0, 0, 0, 0, 0, 0o100644, 0, 0, len(content))
    entry = pack(">10I20sH", *stat_fields, blob, len(name)) + name
    padding = b"\0" * (8 - len(entry) % 8)
    body = pack(">4sII", b"DIRC", 2, 1) + entry + padding
    index = metadata / "index"
    index.write_bytes(body + sha1(body).digest())

    repo = Repository(
        linked, PLANNING, profile=GitRuntimeProfile(executable=Path(executable))
    )
    assert repo.identity == f"{common.resolve()}:{PLANNING}"
    refs = GitRefAdapter(repo)
    target_ref = RefIdentity(PLANNING)
    assert Worktree(linked, target_ref) in refs.worktrees()
    assert tracked.read_bytes() == content
    tracked.write_bytes(b"unsynced author edit\n")
    staged = index.read_bytes()
    assert staged.startswith(b"DIRC")
    assert target.read_text().strip() == before

    saved = RefIdentity("refs/aitm/recovery/saved")
    refs.apply_transaction(
        (RefUpdate(target_ref, after, before), RefUpdate(saved, before, None))
    )

    assert target.read_text().strip() == after
    assert (common / saved.name).read_text().strip() == before
    assert index.read_bytes() == staged
    assert tracked.read_bytes() == b"unsynced author edit\n"

    uncommitted = RefIdentity("refs/aitm/recovery/uncommitted")
    with pytest.raises(GitCommandError, match="update-ref"):
        refs.apply_transaction(
            (RefUpdate(uncommitted, stale, None), RefUpdate(target_ref, stale, before))
        )
    assert not (common / uncommitted.name).exists()
    assert target.read_text().strip() == after
    assert index.read_bytes() == staged
    assert tracked.read_bytes() == b"unsynced author edit\n"


def test_git_read_adapter_returns_pinned_binary_bytes_and_missing_paths(
    tmp_path, monkeypatch
):
    executable = which("git")
    assert executable is not None
    root = tmp_path / "repo\nwith pinned bytes"
    common, branches = seed_git_directory(root)
    content = b"pinned\x00payload\n"
    revision, tree = commit(common, content)
    replacement, _ = commit(common, b"replacement data\n")
    (branches / "records").write_text(f"{revision}\n")
    replacements = common / "refs/replace"
    replacements.mkdir()
    (replacements / revision).write_text(f"{replacement}\n")

    linked = tmp_path / "linked with spaces"
    _seed_linked_checkout(common, linked)

    monkeypatch.setenv("GIT_DIR", str(tmp_path / "ambient"))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path / "ambient-worktree"))
    profile = GitRuntimeProfile(
        executable=Path(executable), environment={"GIT_NO_REPLACE_OBJECTS": "0"}
    )
    repo = Repository(linked, PLANNING, profile=profile)
    assert repo.identity == f"{common.resolve()}:{PLANNING}"
    snapshot = repo.tip()

    assert (snapshot.revision, snapshot.tree) == (revision, tree)
    assert repo.read_blobs(snapshot.tree, ("author.txt", "missing.txt")) == {
        "author.txt": content,
        "missing.txt": None,
    }
