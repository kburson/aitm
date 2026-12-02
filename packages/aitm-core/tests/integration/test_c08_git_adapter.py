"""Check installed Git's linked-checkout and ref-transaction contracts."""

from hashlib import sha1
from zlib import compress

from aitm_core.store.gate import RefIdentity, _worktrees
from aitm_core.store.objects import Repository
from tests.support.c07 import PLANNING


def test_git_ref_transaction_preserves_linked_checkout_index_and_dirty_file(tmp_path):
    root = tmp_path / "repo"
    common = root / ".git"
    branches = common / "refs/heads"
    branches.mkdir(parents=True)
    (common / "HEAD").write_text("ref: refs/heads/trunk\n")
    (common / "config").write_text(
        "[core]\nrepositoryformatversion = 0\nbare = false\n"
        "[user]\nname = Adapter fixture\nemail = fixture@example.invalid\n"
    )

    def object_id(kind, body):
        payload = f"{kind} {len(body)}\0".encode() + body
        digest = sha1(payload).hexdigest()
        path = common / "objects" / digest[:2] / digest[2:]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(compress(payload))
        return digest

    def commit(content, parent=None):
        blob = object_id("blob", content)
        tree = object_id("tree", b"100644 author.txt\0" + bytes.fromhex(blob))
        parents = f"parent {parent}\n" if parent else ""
        identity = "Adapter fixture <fixture@example.invalid> 1700000000 +0000"
        return object_id(
            "commit",
            (
                f"tree {tree}\n{parents}author {identity}\ncommitter {identity}\n"
                "\nFixture snapshot\n"
            ).encode(),
        )

    before = commit(b"accepted bytes\n")
    after = commit(b"new shared bytes\n", before)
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
