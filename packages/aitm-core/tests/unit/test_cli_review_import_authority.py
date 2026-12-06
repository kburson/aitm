"""Fence review import and exact-content acceptance at CLI authority boundaries."""

from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.cli import review_import
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome

_DOC = ".aitm/stories/000/42/plan.md"
_BIND = (
    "--story",
    "42",
    "--binding",
    "binding",
    "--generation",
    "1",
    "--session",
    "session",
)
_POLICY = SimpleNamespace(documents=SimpleNamespace(assurances=("declared-manual",)))


@pytest.fixture
def installed_review(monkeypatch):
    current = SimpleNamespace(revision="planning-tip", tree="planning-tree")
    repo = object()
    store = SimpleNamespace(read_tree=lambda revision: current)
    workspace = SimpleNamespace(repo=repo)
    installation = SimpleNamespace(store=SimpleNamespace(planning_remote=None))
    staged = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING,
        evidence=("current policy",),
        views=SimpleNamespace(
            planning=SimpleNamespace(observed_commit=current.revision),
            shared=None,
        ),
        policy=SimpleNamespace(
            source=SimpleNamespace(digest="a" * 64),
            config=SimpleNamespace(review=_POLICY),
        ),
    )
    monkeypatch.setattr(review_import, "Repository", lambda *_: repo)
    monkeypatch.setattr(
        review_import, "_active_installation", lambda _: (installation, None)
    )
    monkeypatch.setattr(review_import, "Workspace", lambda _: workspace)
    monkeypatch.setattr(review_import, "preflight_policy", lambda _: staged)
    monkeypatch.setattr(review_import, "backend", lambda *_: store)
    return workspace, staged, installation


@pytest.mark.parametrize(
    ("case", "outcome", "reason"),
    [
        ("foreign story", LocalOutcome.CONFLICT, "belongs to another story"),
        ("preflight blocked", LocalOutcome.UNAVAILABLE, "current policy"),
        ("no planning ref", LocalOutcome.UNAVAILABLE, "policy_refresh"),
        ("bad hash", LocalOutcome.INTEGRITY_ERROR, "expected-base requires"),
        (
            "bad identity",
            LocalOutcome.INTEGRITY_ERROR,
            "invalid retained review record identity",
        ),
        (
            "identity map missing",
            LocalOutcome.INTEGRITY_ERROR,
            "explicit identity mapping",
        ),
    ],
)
def test_review_import_refuses_unqualified_coordinates_before_intake(
    installed_review, case, outcome, reason, monkeypatch
):
    _, staged, _ = installed_review
    expected = "bad hash" if case == "bad hash" else "absent"
    record = "bad/id" if case == "bad identity" else "review"
    path = ".aitm/stories/000/41/plan.md" if case == "foreign story" else _DOC
    if case == "preflight blocked":
        staged.outcome = LocalOutcome.UNAVAILABLE
    if case == "no planning ref":
        staged.views.planning.observed_commit = None

    def reconstruct(folder):
        assert case == "identity map missing" and folder == Path("fixture")
        return SimpleNamespace(manifest=SimpleNamespace(outcome="passed"))

    monkeypatch.setattr(review_import, "reconstruct_bundle", reconstruct)
    monkeypatch.setattr(
        review_import,
        "import_review",
        lambda *_: pytest.fail("unqualified review reached intake"),
    )
    result = review_import.handle(
        ("review", "import"),
        (
            "fixture",
            *_BIND,
            "--doc",
            path,
            "--expected-base",
            expected,
            "--record",
            record,
        ),
    )
    assert result.local == outcome
    assert reason in result.evidence[0]


@pytest.mark.parametrize(
    "case", ["preflight blocked", "implementation lease", "unowned document"]
)
def test_document_acceptance_refuses_missing_authority_or_working_content(
    installed_review, case, monkeypatch
):
    workspace, staged, _ = installed_review
    unavailable = case == "preflight blocked"
    if unavailable:
        staged.outcome = LocalOutcome.UNAVAILABLE
    else:
        workspace.lock = nullcontext
        lease = SimpleNamespace(
            paths=(),
            purpose=BindingPurpose.PLANNING
            if case == "unowned document"
            else BindingPurpose.IMPLEMENTATION,
        )
        workspace.require = lambda *_: lease
        monkeypatch.setattr(
            review_import, "_review_policy", lambda _: (object(), b"map")
        )
        monkeypatch.setattr(
            review_import,
            "backend",
            lambda *_: SimpleNamespace(
                read_tree=lambda rev: rev,
                read=lambda _, paths: dict.fromkeys(paths, b"source document"),
            ),
        )

    result = review_import.accept("plan", (*_BIND, "--doc", _DOC, "--review", "review"))
    if unavailable:
        assert result.local == LocalOutcome.UNAVAILABLE
        assert result.evidence == ("current policy",)
    else:
        assert result.local == LocalOutcome.CONFLICT
        assert result.evidence == (
            (
                "document acceptance requires a planning binding"
                if case == "implementation lease"
                else "acceptance requires the current bound authored bytes"
            ),
        )


@pytest.mark.parametrize(
    ("case", "error", "reason"),
    [
        ("bad identifier", ValueError, "identify a retained capsule"),
        ("no capsule", review_import.ReviewConflict, "capsule is unavailable"),
        (
            "unrelated path",
            review_import.ReviewConflict,
            "escaped its retained capsule",
        ),
        ("missing blob", review_import.ReviewConflict, "collateral changed"),
    ],
)
def test_retained_review_rejects_corrupt_or_unavailable_collateral_without_writing(
    case, error, reason, monkeypatch
):
    capsule = ".aitm/stories/000/42/reviews/pinned"
    capsule_paths = {
        "no capsule": (),
        "unrelated path": (".aitm/ignored.md",),
        "missing blob": (f"{capsule}/response.md",),
    }
    snapshot = SimpleNamespace(tree="planning-tree")

    def lookup(tree, prefix):
        assert (tree, prefix) == (snapshot.tree, capsule)
        return capsule_paths[case]

    workspace = SimpleNamespace(repo=SimpleNamespace(tree_path_names_under=lookup))
    context = SimpleNamespace(
        snapshot=snapshot,
        backend=SimpleNamespace(read=lambda _, paths: dict.fromkeys(paths)),
    )
    monkeypatch.setattr(
        review_import, "LevelRecord", lambda *_: SimpleNamespace(capsule=capsule)
    )
    monkeypatch.setattr(
        review_import, "TemporaryDirectory", lambda **_: nullcontext(Path("/fixture"))
    )
    monkeypatch.setattr(
        review_import,
        "BUNDLE_FILESYSTEM",
        SimpleNamespace(
            write_retained_review_file=lambda *_: pytest.fail(
                "unqualified collateral was written"
            ),
        ),
    )
    selected = "bad/identity" if case == "bad identifier" else "review"
    with pytest.raises(error, match=reason):
        review_import._retained_review(workspace, context, 42, _DOC, selected, _POLICY)


def test_locally_retained_ineligible_review_preserves_no_publication_status(
    installed_review, monkeypatch
):
    workspace, _, _ = installed_review
    bundle = SimpleNamespace(manifest=SimpleNamespace(outcome="round-cap"))
    monkeypatch.setattr(review_import, "reconstruct_bundle", lambda _: bundle)

    def retain(request, candidate, expected):
        assert request.workspace is workspace and request.path == _DOC
        assert request.observed_publication == PublicationOutcome.NOT_APPLICABLE
        assert not request.project_authored and candidate is bundle and expected is None
        return SimpleNamespace(
            command=CommandResult(operation_id="retained", local=LocalOutcome.COMPLETED)
        )

    monkeypatch.setattr(review_import, "import_review", retain)
    result = review_import.handle(
        ("review", "import"),
        (
            "fixture-folder",
            *_BIND,
            "--doc",
            _DOC,
            "--expected-base",
            "absent",
        ),
    )
    assert result.local == LocalOutcome.COMPLETED
    assert result.evidence == (
        "Review retained without current acceptance eligibility.",
    )
