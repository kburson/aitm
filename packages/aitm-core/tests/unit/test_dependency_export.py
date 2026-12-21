"""The public export boundary, with repository and lifecycle inputs isolated."""

from unittest.mock import Mock

import pytest

from aitm_core import dependency_export as dep
from aitm_core.index.schema import IndexRow
from aitm_core.models.lifecycle import Relationships
from aitm_core.models.operations import story_event_path
from aitm_core.store.backend import Snapshot

TIP = Snapshot("private/path", "a" * 40, "b" * 40)
ONE = dep.Permission(id=1, title="Prepare")
TWO = dep.Permission(id=2, title="Deliver")


@pytest.fixture
def source(monkeypatch):
    repo = Mock(identity=TIP.store)
    repo.tip.return_value = TIP
    repo.read_commit_object.return_value = (
        b"committer Test <a@example.org> 100 +0000\n\nmessage"
    )
    entries = {1: Relationships(), 2: Relationships(blocked_by=(1,))}
    repo.tree_path_names_under.side_effect = lambda *_: tuple(
        story_event_path(i) for i in entries
    )
    repo.read_blobs.side_effect = lambda tree, paths: {
        p: b"raw" if int(p.split("/")[-2]) in entries else None for p in paths
    }

    def fold(owner, path, raw):
        n = int(owner.split("/")[1])
        return IndexRow(
            key=owner,
            kind="story",
            story_id=n,
            path=path,
            title="Secret",
            state="plan",
            text="private",
            relationships=entries[n],
        ), ()

    monkeypatch.setattr(dep, "_story", fold)
    return repo, entries


def read(source, *permissions, **settings):
    profile = dep.Profile(
        key="private-local-v1", stories=permissions or (ONE, TWO), **settings
    )
    pin = dep.Pin(
        repository=dep.repository_digest(TIP.store),
        commit=TIP.revision,
        tree=TIP.tree,
        profile_digest=profile.digest(),
    )
    return dep.export_dependencies(source[0], pin, profile)


@pytest.mark.parametrize("hint", [(), (2,)])
def test_dependent_is_authority(source, hint):
    source[1][1] = Relationships(blocking=hint)
    view = read(source)
    a, b = view.stories
    assert a.blocking == hint and b.blocked_by == (1,)
    assert a.incoming == a.outgoing == "complete"
    assert "Secret" not in view.wire() and "private/path" not in view.wire()
    assert view.cutoff.isoformat() == "1970-01-01T00:01:40+00:00"
    assert dep.DependencySnapshot.model_validate_json(view.wire()) == view


def test_hidden_intermediate(source):
    repo, entries = source
    opts = dict(restricted=True, include_state=False, include_blocking=False)
    before = read(source, **opts)
    entries[99] = Relationships(blocked_by=(1,), blocking=(2,))
    entries[1] = Relationships(blocking=(99,))
    entries[2] = Relationships(blocked_by=(1, 99))
    after = read(source, **opts)
    assert before.wire() == after.wire()
    assert '"state":' not in after.wire() and '"blocking":' not in after.wire()
    assert after.stories[1].blocked_by == (1,)
    assert all(r.outgoing == r.incoming == "restricted" for r in after.stories)
    repo.tree_path_names_under.assert_not_called()
    assert story_event_path(99) not in repo.read_blobs.call_args.args[1]


def test_optional_unresolved(source):
    del source[1][1]
    with pytest.raises(dep.Unavailable):
        read(source)
    view = read(
        source,
        dep.Permission(
            id=1, title="Never", required=False, link="https://example.org/secret"
        ),
        TWO,
    )
    assert (
        view.unresolved == (1,)
        and "Never" not in view.wire()
        and "secret" not in view.wire()
    )
    assert view.stories[0].incoming == view.stories[0].outgoing == "partial"


def test_incomplete_zero(source):
    source[1][2] = Relationships()
    assert read(source).stories[0].outgoing == "complete"
    assert (
        read(
            source,
            ONE,
            dep.Permission(id=2, title="External", required=False, incomplete=True),
        )
        .stories[0]
        .outgoing
        == "partial"
    )


@pytest.mark.parametrize("field", ["repository", "commit", "tree", "profile_digest"])
def test_wrong_pin(source, field):
    profile = dep.Profile(key="private-local-v1", stories=(ONE, TWO))
    pin = dep.Pin(
        repository=dep.repository_digest(TIP.store),
        commit=TIP.revision,
        tree=TIP.tree,
        profile_digest=profile.digest(),
    )
    with pytest.raises(dep.Unavailable):
        dep.export_dependencies(
            source[0],
            pin.model_copy(update={field: "c" * len(getattr(pin, field))}),
            profile,
        )
    source[0].read_blobs.assert_not_called()


@pytest.mark.parametrize(
    "fault",
    [
        "tip",
        "missing",
        "incomplete",
        "containment",
        "cycle",
        "unlisted",
        "failure",
        "duplicate",
    ],
)
def test_holds(source, fault):
    repo, entries = source
    permissions = (ONE, TWO)
    if fault == "tip":
        repo.tip.side_effect = [TIP, Snapshot(TIP.store, "d" * 40, TIP.tree)]
    if fault == "missing":
        entries[1] = None
    if fault == "incomplete":
        permissions = (ONE.model_copy(update={"incomplete": True}), TWO)
    if fault == "containment":
        entries[1] = Relationships(children=(2,))
    if fault == "cycle":
        entries[1] = Relationships(parent=2, children=(2,))
        entries[2] = Relationships(parent=1, children=(1,))
    if fault == "unlisted":
        entries[3] = Relationships()
    if fault == "failure":
        repo.read_blobs.side_effect = ValueError("Secret")
    if fault == "duplicate":
        permissions = (ONE, TWO, ONE)
    with pytest.raises(dep.Unavailable, match="^dependency export unavailable$"):
        read(source, *permissions)


def test_unreadable_hint_is_not_empty(source):
    # D2 reverse-only retains a discrepancy without treating an unknown hint as empty.
    unknown = dep.Permission(id=1, title="Prepare", hints_unavailable=True)
    view = read(source, unknown, TWO)
    assert view.stories[0].blocking is None
    assert '"blocking":null' in view.wire()
    assert view.stories[1].blocked_by == (1,)


def test_full_scope_checks_even_withheld_references(source):
    source[1][1] = Relationships(blocking=(77,))
    with pytest.raises(dep.Unavailable):
        read(source, include_blocking=False)


def test_unresolved_child_cannot_have_two_parents(source):
    for number in (1, 2):
        source[1][number] = Relationships(children=(3,))
    with pytest.raises(dep.Unavailable):
        read(source, ONE, TWO, dep.Permission(id=3, title="External", required=False))
