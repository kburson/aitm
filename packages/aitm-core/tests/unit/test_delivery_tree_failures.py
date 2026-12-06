"""Reject contradictory literal Git evidence before target mutation."""

from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from aitm_core.delivery import trees
from aitm_core.store.objects import GitCommandError

BASE = "1" * 40
HEAD = "2" * 40
TREE = "3" * 40


@pytest.mark.parametrize(
    ("is_commit", "header", "message"),
    [
        (False, b"", "literal commit"),
        (True, b"parent 123\n\nmessage", "tree evidence is unavailable"),
    ],
)
def test_delivery_commit_refuses_nonliteral_or_malformed_commit(
    is_commit, header, message
):
    repo = SimpleNamespace(
        _oid=lambda ref: ref,
        is_commit=lambda _: is_commit,
        read_commit_object=lambda _: header,
    )
    with pytest.raises(trees.DeliveryTreeError, match=message):
        trees.commit_and_parents(repo, HEAD)


@pytest.mark.parametrize(
    ("returncode", "stdout"),
    [
        (1, b""),
        (0, f"{BASE}\n{HEAD}\n".encode()),
    ],
)
def test_clean_merge_requires_one_literal_merge_base(returncode, stdout):
    def run(*argv):
        assert argv == ("merge-base", "--all", BASE, HEAD)
        return SimpleNamespace(stdout=stdout, returncode=returncode)

    with pytest.raises(trees.DeliveryTreeError, match="unique literal merge base"):
        trees.exact_merge_base(
            SimpleNamespace(_oid=lambda ref: ref, _run=run), BASE, HEAD
        )


@pytest.mark.parametrize(
    ("code", "error", "message"),
    [
        (1, trees.DeliveryTreeError, "conflict resolution"),
        (2, GitCommandError, "merge-tree"),
        (0, trees.DeliveryTreeError, "did not return a tree"),
    ],
)
def test_merge_calculation_reports_conflict_failure_and_wrong_object_type(
    code, error, message
):
    def run(*argv):
        assert argv == ("merge-tree", "--write-tree", BASE, HEAD)
        return SimpleNamespace(
            stdout=f"{TREE}\n".encode(), stderr=b"failed", returncode=code
        )

    repo = SimpleNamespace(_oid=lambda ref: ref, _run=run, is_tree=lambda _: False)
    with pytest.raises(error, match=message):
        trees.merge_tree(repo, BASE, HEAD)


def test_clean_integration_rejects_base_drift_before_opening_scratch(monkeypatch):
    monkeypatch.setattr(trees, "exact_merge_base", lambda *_: "4" * 40)

    @contextmanager
    def unexpected_scratch(_):
        pytest.fail("base drift reached temporary object storage")
        yield

    monkeypatch.setattr(trees, "isolated_objects", unexpected_scratch)
    with pytest.raises(trees.DeliveryTreeError, match="differs from the pinned"):
        trees.clean_integration_tree(
            SimpleNamespace(_oid=lambda ref: ref), BASE, HEAD, BASE
        )
