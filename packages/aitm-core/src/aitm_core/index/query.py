"""Query an exact indexed tree with an equivalent real-tree fallback."""

from dataclasses import dataclass

from .build import IndexView, index_snapshot
from .schema import IndexRow
from .schema import Query as Query
from .storage import IndexStorageError


@dataclass(frozen=True, slots=True)
class QueryResult:
    commit: str
    tree: str
    source: str
    rows: tuple[IndexRow, ...]


def query(view: IndexView, filter: Query) -> QueryResult:
    """Select from a single read transaction or rebuild only the requested tree."""
    snapshot = view.snapshot
    if snapshot != view.repository.read_tree(snapshot.revision):
        raise ValueError("query snapshot does not name the pinned repository tree")
    try:
        rows = view.storage.read(view.database, snapshot.tree, filter)
        if rows is None and view.repository.tip().tree == snapshot.tree:
            # Only a current writer may advance the persisted cache.
            index_snapshot(
                snapshot,
                repository=view.repository,
                database=view.database,
                storage=view.storage,
            )
            rows = view.storage.read(view.database, snapshot.tree, filter)
        if rows is not None:
            return QueryResult(snapshot.revision, snapshot.tree, "index", rows)
    except (OSError, IndexStorageError, ValueError):
        pass
    rows = view.storage.exact(snapshot.tree, filter, view.project)
    return QueryResult(snapshot.revision, snapshot.tree, "tree", rows)
