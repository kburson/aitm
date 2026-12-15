"""One installed read's positive, immutable Git observations.

Repository disables replace objects. Only full OIDs validated by the native
adapter can enter the object caches. Ref tips, worktrees and ancestry remain live.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field

from aitm_core.store.backend import Blobs, Snapshot
from aitm_core.store.objects import Repository


@dataclass(frozen=True)
class ReadRepository(Repository):
    _names: set[str] = field(default_factory=set, init=False, compare=False, repr=False)
    _trees: dict[str, Snapshot] = field(
        default_factory=dict, init=False, compare=False, repr=False
    )
    _files: dict[tuple[str, tuple[str, ...]], Blobs] = field(
        default_factory=dict, init=False, compare=False, repr=False
    )
    _regular: set[tuple[str, str]] = field(
        default_factory=set, init=False, compare=False, repr=False
    )
    _commits: set[str] = field(
        default_factory=set, init=False, compare=False, repr=False
    )

    def validate_ref_name(self, name: str) -> None:
        if name not in self._names:
            super().validate_ref_name(name)
            self._names.add(name)

    def read_tree(self, oid: str) -> Snapshot:
        if oid not in self._trees:
            self._trees[oid] = super().read_tree(oid)
        return self._trees[oid]

    def is_commit(self, revision: str) -> bool:
        if revision not in self._commits:
            if not super().is_commit(revision):
                return False
            self._commits.add(revision)
        return True

    def has_regular_blob(self, tree: str, path: str) -> bool:
        key = tree, path
        if key not in self._regular:
            if not super().has_regular_blob(tree, path):
                return False
            self._regular.add(key)
        return True

    def read_blobs(self, tree: str, paths: Sequence[str]) -> Blobs:
        key = tree, tuple(paths)
        if key not in self._files:
            result = super().read_blobs(tree, key[1])
            if None in result.values():
                return result
            self._files[key] = result
        return dict(self._files[key])
