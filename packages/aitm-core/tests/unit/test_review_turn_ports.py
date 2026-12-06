"""Test review turns and capsule immutability with fake planning ports."""

import json
from functools import partial
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.events import StoryState
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner, story_event_path
from aitm_core.reviews import turns
from aitm_core.reviews.anchors import SourceReference, TimingAnchor
from aitm_core.reviews.native import ValidatedBundle
from aitm_core.reviews.portable import Original, PortableResponse, ReconstructedReview
from aitm_core.store.backend import OperationResult, Snapshot

STORY = 36
PATH = ".aitm/stories/000/36/design/design.md"
ID = "review-36-" + "a" * 24
POLICY = "d" * 64
SUBMITTED = "2026-12-06T11:01:00Z"
PRIOR = "2026-12-06T11:00:00Z"
LATER = "2026-12-06T11:02:00Z"
BASE = b"---\nschema: aitm.doc/v1\nstory: 36\nrole: design\n---\n# Base\n"
DIGEST = sha256(BASE).hexdigest()
SNAPSHOT = Snapshot("planning", "b" * 40, "c" * 40)
EVENTS = story_event_path(STORY)


@pytest.fixture
def capsule(monkeypatch):
    bodies = {EVENTS: b""}
    backend = Mock()
    backend.read.side_effect = lambda _snapshot, paths: {
        path: bodies.get(path) for path in paths
    }
    publish = Mock(
        return_value=OperationResult(
            CommandResult(operation_id="turn", local=LocalOutcome.COMPLETED), SNAPSHOT
        )
    )
    context = turns.ReviewContext(
        backend,
        SNAPSHOT,
        OperationOwner(actor=EventActor(kind="agent")),
        POLICY,
        "turn",
        SUBMITTED,
        publish,
    )
    level = turns.LevelRecord(context, STORY, ID, PATH, "xpr")
    state = StoryState(story_id=STORY, domains={"lifecycle": object()})
    fold = Mock(return_value=state)
    monkeypatch.setattr(turns, "fold", fold)
    entry = SimpleNamespace(
        level="xpr",
        path=PATH,
        opening=SimpleNamespace(raw_digest=DIGEST, opened_at=PRIOR),
        turns={},
        completion=None,
    )
    retained = Mock(return_value={ID: entry})
    monkeypatch.setattr(turns, "_reviews", retained)
    return SimpleNamespace(
        level=level,
        entry=entry,
        state=state,
        bodies=bodies,
        fold=fold,
        retained=retained,
    )


@pytest.mark.parametrize(
    "mode",
    [
        "missing-story",
        "no-lifecycle",
        "missing-capsule",
        "foreign-identity",
        "invalid-document",
        "changed-opening",
    ],
)
def test_review_capsule_refuses_uninitialized_or_different_evidence(capsule, mode):
    context = capsule.level.context
    operation = partial(turns.load_level, context, STORY, ID)
    if mode == "missing-story":
        capsule.bodies.pop(EVENTS)
    elif mode == "no-lifecycle":
        capsule.fold.return_value = StoryState(story_id=STORY)
    elif mode == "missing-capsule":
        capsule.retained.return_value = {}
    elif mode == "foreign-identity":
        capsule.entry.path = ".aitm/stories/000/36/design/another.md"
        operation = partial(turns._existing, capsule.level, capsule.state)
    elif mode == "invalid-document":
        operation = partial(turns._document, BASE, STORY + 1, PATH)
    else:
        capsule.entry.opening.raw_digest = "d" * 64
        request = turns.OpenReviewRequest(context, STORY, PATH, "xpr", BASE)
        capsule.retained.return_value = {
            "review-36-"
            + sha256(context.operation_id.encode()).hexdigest()[:24]: capsule.entry
        }
        operation = partial(turns.open_review, request)
    errors = {
        "missing-story": "story is unavailable",
        "no-lifecycle": "not an initialized story",
        "missing-capsule": "capsule is unavailable",
        "foreign-identity": "belongs to another",
        "invalid-document": "authored design or plan",
        "changed-opening": "bound to different raw bytes",
    }
    with pytest.raises(turns.ReviewError, match=errors[mode]):
        operation()
    context.publish.assert_not_called()


@pytest.mark.parametrize(
    "mode", ["event-changed", "original-changed", "already-retained"]
)
def test_persistence_never_replaces_conflicting_review_evidence(capsule, mode):
    path = f"{capsule.level.capsule}/base.md"
    capsule.bodies[path] = BASE
    if mode == "event-changed":
        capsule.bodies[EVENTS] = b"changed"
    elif mode == "original-changed":
        capsule.bodies[path] = b"changed"
    operation = partial(
        turns._persist,
        capsule.level,
        b"",
        capsule.state,
        {path: BASE},
        (),
        intent="open",
    )
    if mode == "already-retained":
        assert operation().command.local is LocalOutcome.COMPLETED
    else:
        with pytest.raises(
            turns.ReviewConflict,
            match="event stream changed|immutable review evidence differs",
        ):
            operation()
    capsule.level.context.publish.assert_not_called()


def response(role="reviewer", round_=1, **updates):
    header = {
        "schema": "aitm.review-response/v0",
        "level": "xpr",
        "story": STORY,
        "role": role,
        "round": round_,
        "artifact_path": PATH,
        "artifact_digest": f"sha256:{DIGEST}",
        "submitted_at": SUBMITTED,
        "agent": {"provider": "p", "host": "host", "model_id": "m", "effort": "high"},
    }
    if role == "author":
        header["patch"] = f"patch-{round_:03d}.diff"
    return header | updates


def original(header, *, decision="accepted"):
    raw = "---\n" + "\n".join(
        f"{name}: {json.dumps(value)}" for name, value in header.items()
    )
    raw += "\n---\n"
    if decision is not None:
        raw += f"## Decision\n\n{decision}\n"
    return Original(f"{header['role']}-response-{header['round']}.md", raw.encode())


@pytest.mark.parametrize(
    "mode",
    [
        "wrong-capsule",
        "no-agent",
        "no-verdict",
        "wrong-author",
        "native-claim",
        "native-no-source",
        "native-unproven",
        "recorded",
        "exact-predecessor",
        "bad-predecessor-hash",
        "wrong-start-source",
        "future-start",
    ],
)
def test_review_turn_fact_qualifies_only_bound_timing_and_evidence(capsule, mode):
    header = response()
    decision = "accepted"
    predecessor, anchor = None, None
    if mode == "wrong-capsule":
        header["story"] += 1
    elif mode == "no-agent":
        del header["agent"]
    elif mode == "no-verdict":
        decision = None
    elif mode == "wrong-author":
        header = response(role="author", patch="patch-999.diff")
    elif mode == "native-claim":
        header.update(
            session_identity_kind="native-fingerprint",
            reviewer_session="sha256:" + POLICY,
        )
        anchor = TimingAnchor(
            "claim",
            PRIOR,
            SourceReference("native/manifest.md", "sha256:" + POLICY),
            "claim-1",
        )
    elif mode == "native-no-source":
        anchor = TimingAnchor("unknown", None, None)
    elif mode == "native-unproven":
        header.update(
            session_identity_kind="native-fingerprint",
            reviewer_session="sha256:" + POLICY,
        )
    elif mode in {"recorded", "future-start"}:
        header.update(
            start_basis="recorded", started_at=PRIOR if mode == "recorded" else LATER
        )
    else:
        predecessor = original(
            response(role="author", submitted_at=PRIOR), decision=None
        )
        header = response(
            round_=2,
            start_basis="prior-submit",
            started_at=PRIOR,
            start_source="other.md"
            if mode == "wrong-start-source"
            else predecessor.name,
            start_source_digest="sha256:" + POLICY
            if mode == "bad-predecessor-hash"
            else predecessor.raw_digest,
        )
    expected = {
        "wrong-capsule": "belongs to another capsule",
        "no-agent": "requires participant and submission",
        "no-verdict": "lacks an explicit decision",
        "wrong-author": "requires its numbered patch",
        "bad-predecessor-hash": "different predecessor digest",
        "future-start": "start follows submission",
    }.get(mode)
    args = (
        capsule.level,
        PortableResponse.model_validate(header),
        original(header, decision=decision),
        predecessor,
        anchor,
    )
    if expected:
        with pytest.raises(turns.ReviewError, match=expected):
            turns._fact(*args)
    else:
        fact = turns._fact(*args)
        assert fact.start_basis == {
            "native-claim": "claim",
            "recorded": "recorded",
            "exact-predecessor": "prior-submit",
        }.get(mode, "unknown")
        assert fact.decision == "pass"
        if mode == "native-claim":
            assert fact.start_ref.endswith("/claim-1")
        elif mode == "exact-predecessor":
            assert fact.start_ref.endswith(
                f"{predecessor.name}#{predecessor.raw_digest}"
            )


@pytest.mark.parametrize(
    "mode",
    [
        "completed",
        "unopened",
        "missing-base",
        "missing-predecessor",
        "wrong-predecessor-hash",
        "wrong-review-input",
        "unanswered-findings",
        "valid-predecessor",
    ],
)
def test_provisional_turn_requires_exact_opening_and_predecessor(
    capsule, monkeypatch, mode
):
    level, entry = capsule.level, capsule.entry
    if mode == "completed":
        entry.completion = object()
    elif mode == "unopened":
        entry.opening = None
    if mode in {"completed", "unopened", "missing-base"}:
        header = response()
    else:
        role, round_ = (
            ("author", 1)
            if mode in {"unanswered-findings", "valid-predecessor"}
            else ("reviewer", 2)
        )
        header = response(
            role,
            round_,
            answered_finding_ids=["F1"] if mode == "valid-predecessor" else [],
        )
        previous_role = "reviewer" if role == "author" else "author"
        prior = original(response(previous_role, 1), decision=None)
        if mode != "missing-predecessor":
            capsule.bodies[f"{level.capsule}/{prior.name}"] = prior.raw
            entry.turns[(1, previous_role)] = SimpleNamespace(
                source_digest="changed"
                if mode == "wrong-predecessor-hash"
                else prior.raw_digest.removeprefix("sha256:"),
                output_digest="changed" if mode == "wrong-review-input" else DIGEST,
                finding_ids=("F1",),
            )
    persist = Mock()
    monkeypatch.setattr(turns, "_persist", persist)
    message = {
        "completed": "cannot acquire a new",
        "unopened": "needs a retained opening",
        "missing-base": "base bytes do not match",
        "missing-predecessor": "retained predecessor fact",
        "wrong-predecessor-hash": "predecessor response bytes do not match",
        "wrong-review-input": "preceding author revision",
        "unanswered-findings": "does not disposition",
    }.get(mode)
    raw = original(header).raw
    if message:
        with pytest.raises(turns.ReviewConflict, match=message):
            turns.record_turn(level, raw)
        persist.assert_not_called()
    else:
        assert turns.record_turn(level, raw) is persist.return_value
        assert persist.call_args.kwargs["additional_reads"] == (
            f"{level.capsule}/reviewer-response-1.md",
        )
        facts = persist.call_args.args[4]
        assert facts[0][2].finding_ids == ("F1",)


@pytest.mark.parametrize(
    "mode",
    [
        "foreign-bundle",
        "wrong-base",
        "reserved-name",
        "different-fact",
        "timing-addendum",
        "omitted-turn",
        "different-completion",
    ],
)
def test_verified_turn_completion_preserves_existing_immutable_facts(
    capsule, monkeypatch, mode
):
    level, entry = capsule.level, capsule.entry
    reviewer = response()
    author = response(role="author")
    originals = (original(reviewer), original(author, decision=None))
    manifest = SimpleNamespace(story=STORY, level="xpr", artifact_path=PATH, rounds=1)
    if mode == "foreign-bundle":
        manifest.story += 1
    elif mode == "wrong-base":
        entry.opening.raw_digest = "changed"
    elif mode == "reserved-name":
        originals += (Original("timing/fake.json", b"fake"),)
    reviewer_record, author_record = tuple(
        map(PortableResponse.model_validate, (reviewer, author))
    )
    facts = [
        turns._fact(level, reviewer_record, originals[0]),
        turns._fact(level, author_record, originals[1]),
    ]
    if mode == "different-fact":
        entry.turns[(1, "reviewer")] = facts[0].model_copy(
            update={"source_digest": POLICY}
        )
    elif mode == "timing-addendum":
        entry.turns[(1, "reviewer")] = facts[0].model_copy(
            update={"start_basis": "recorded", "started_at": PRIOR}
        )
    elif mode == "omitted-turn":
        entry.turns[(2, "reviewer")] = facts[0]
    elif mode == "different-completion":
        entry.completion = object()
    record = ReconstructedReview(
        manifest,
        BASE,
        BASE,
        (SimpleNamespace(reviewer=reviewer_record, author=author_record),),
        originals,
    )
    persist = Mock()
    monkeypatch.setattr(turns, "_persist", persist)
    bundle = ValidatedBundle(record, "xpr", "verified")
    expected = {
        "foreign-bundle": "belongs to another",
        "wrong-base": "base differs",
        "reserved-name": "overlaps generated",
        "different-fact": "disagrees with retained source",
        "omitted-turn": "omits retained",
        "different-completion": "different completion",
    }.get(mode)
    if expected:
        with pytest.raises(turns.ReviewConflict, match=expected):
            turns.complete_review(level, bundle)
        persist.assert_not_called()
    else:
        assert turns.complete_review(level, bundle) is persist.return_value
        files, pending = persist.call_args.args[3:5]
        assert f"{level.capsule}/timing/reviewer-response-1.md.json" in files
        assert not any(
            fact.role == "reviewer"
            for event, _, fact in pending
            if event == "submitted"
        )
