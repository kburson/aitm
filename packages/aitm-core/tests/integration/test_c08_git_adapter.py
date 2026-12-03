"""Check installed Git's pinned read and linked-checkout contracts."""

from hashlib import sha1
from pathlib import Path
from shutil import which
from zlib import compress

from aitm_core.store.gate import RefIdentity, _worktrees
from aitm_core.store.objects import GitRuntimeProfile, Repository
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
    root = tmp_path / "repo"
    common, branches = seed_git_directory(root)
    before, _ = commit(common, b"accepted bytes\n")
    after, _ = commit(common, b"new shared bytes\n", before)
    (branches / "trunk").write_text(f"{before}\n")
    target = branches / "records"
    target.write_text(f"{before}\n")

    repo = Repository(root, PLANNING)
    linked = tmp_path / "linked"
    repo._git("worktree", "add", "--quiet", str(linked), "records")
    assert _worktrees(repo, RefIdentity(PLANNING)) == (str(linked),)
    tracked = linked / "author.txt"
    assert tracked.read_bytes() == b"accepted bytes\n"
    tracked.write_bytes(b"unsynced author edit\n")
    index = common / "worktrees" / linked.name / "index"
    staged = index.read_bytes()
    assert staged.startswith(b"DIRC")
    assert target.read_text().strip() == before

    repo._git(
        "update-ref",
        "--stdin",
        data=(
            f"start\noption no-deref\nupdate {PLANNING} {after} {before}\n"
            "prepare\ncommit\n"
        ).encode(),
    )

    assert target.read_text().strip() == after
    assert index.read_bytes() == staged
    assert tracked.read_bytes() == b"unsynced author edit\n"


def test_git_read_adapter_returns_pinned_binary_bytes_and_missing_paths(
    tmp_path, monkeypatch
):
    executable = which("git")
    assert executable is not None
    root = tmp_path / "repo"
    common, branches = seed_git_directory(root)
    content = b"pinned\x00payload\n"
    revision, tree = commit(common, content)
    replacement, _ = commit(common, b"replacement data\n")
    (branches / "records").write_text(f"{revision}\n")
    replacements = common / "refs/replace"
    replacements.mkdir()
    (replacements / revision).write_text(f"{replacement}\n")

    monkeypatch.setenv("GIT_DIR", str(tmp_path / "ambient"))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path / "ambient-worktree"))
    profile = GitRuntimeProfile(
        executable=Path(executable), environment={"GIT_NO_REPLACE_OBJECTS": "0"}
    )
    repo = Repository(root, PLANNING, profile=profile)
    snapshot = repo.tip()

    assert (snapshot.revision, snapshot.tree) == (revision, tree)
    assert repo.read_blobs(snapshot.tree, ("author.txt", "missing.txt")) == {
        "author.txt": content,
        "missing.txt": None,
    }
