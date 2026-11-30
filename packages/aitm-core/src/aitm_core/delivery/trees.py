"""Compare literal Git history and compute an independent clean integration tree."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.store.objects import GitCommandError, Repository


class DeliveryTreeError(ValueError):
    """The named inputs have no exact clean integration result."""


def commit_and_parents(
    repo: Repository, commit: str
) -> tuple[SourceSnapshot, tuple[str, ...]]:
    oid = repo._oid(commit)
    if repo._git("cat-file", "-t", oid).strip() != b"commit":
        raise DeliveryTreeError("Delivery evidence must name a literal commit.")
    header = repo._git("cat-file", "commit", oid).partition(b"\n\n")[0]
    tree_line, *rows = header.splitlines()
    tree_key, _, tree_value = tree_line.partition(b" ")
    if tree_key != b"tree":
        raise DeliveryTreeError("Commit tree evidence is unavailable.")
    tree = repo._oid(tree_value.decode("ascii"))
    parents = tuple(
        repo._oid(row.split(b" ", 1)[1].decode("ascii"))
        for row in rows
        if row.startswith(b"parent ")
    )
    return SourceSnapshot(commit=oid, tree=tree), parents


def exact_merge_base(repo: Repository, previous: str, source: str) -> str:
    result = repo._run("merge-base", "--all", repo._oid(previous), repo._oid(source))
    bases = result.stdout.decode("ascii").splitlines()
    if result.returncode or len(bases) != 1:
        raise DeliveryTreeError("A unique literal merge base is required.")
    return repo._oid(bases[0])


@contextmanager
def isolated_objects(repo: Repository):
    """Use a disposable object database with the original objects as read-only alternates."""
    object_format = "sha1" if repo.oid_length == 40 else "sha256"
    objects = (
        repo._git("rev-parse", "--path-format=absolute", "--git-path", "objects")
        .decode()
        .strip()
    )
    with TemporaryDirectory(prefix="aitm-delivery-tree-") as scratch:
        root = Path(scratch)
        repo._git(
            "init", "--quiet", "--bare", f"--object-format={object_format}", str(root)
        )
        (root / "objects/info/alternates").write_text(objects + "\n")
        yield Repository(root, "refs/heads/aitm-delivery-tree")


def merge_tree(
    repo: Repository, previous: str, source: str, base: str | None = None
) -> str:
    previous, source = repo._oid(previous), repo._oid(source)
    options = () if base is None else (f"--merge-base={repo._oid(base)}",)
    result = repo._run("merge-tree", "--write-tree", *options, previous, source)
    if result.returncode == 1:
        raise DeliveryTreeError("The authorized inputs require conflict resolution.")
    if result.returncode:
        raise GitCommandError("merge-tree", result.stderr)
    tree = repo._oid(result.stdout.decode("ascii").splitlines()[0])
    if repo._git("cat-file", "-t", tree).strip() != b"tree":
        raise DeliveryTreeError(
            "The clean integration calculation did not return a tree."
        )
    return tree


def clean_integration_tree(
    repo: Repository, previous: str, source: str, base: str
) -> str:
    """Run the ordinary Git merge calculation without touching the caller's refs or index."""
    previous, source, base = (repo._oid(commit) for commit in (previous, source, base))
    if exact_merge_base(repo, previous, source) != base:
        raise DeliveryTreeError(
            "The observed merge base differs from the pinned input."
        )
    with isolated_objects(repo) as scratch:
        return merge_tree(scratch, previous, source)
