"""Check exact-content review coverage independently of store publication."""

import tomllib
from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from pathlib import PurePosixPath

import pytest

from aitm_core.documents import canonicalize, rewrite_metadata
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import ReviewPolicy
from aitm_core.models.documents import DocumentSchema, Metadata
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationOwner,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.reviews.acceptance import (
    ApplicabilityResult,
    DocumentInput,
    ReviewRecord,
    accept_document,
    evaluate_acceptance,
)
from aitm_core.reviews.policy import ValidatedReview
from aitm_core.reviews.portable import Original, PortableManifest, ReconstructedReview
from aitm_core.reviews.turns import ReviewContext
from aitm_core.services import ServicePorts
from aitm_core.store.memory_backend import MemoryBackend
from tests.support.c07 import settings_at
from tests.unit.test_c15 import graduated

DESIGN_PATH = ".aitm/stories/000/16/design/current.md"
PLAN_PATH = ".aitm/stories/000/16/plan/current.md"


def document(content, *, story=16, role="design", path=DESIGN_PATH):
    raw = (
        f"---\nschema: aitm.doc/v1\nstory: {story}\nrole: {role}\n---\n{content}\n"
    ).encode()
    return DocumentInput(story, path, role, raw)


def record(level, content, **coordinates):
    doc = document(content, **coordinates)
    digest = "sha256:" + sha256(doc.raw).hexdigest()
    manifest = PortableManifest.model_validate(
        {
            "schema": "aitm.review-manifest/v0",
            "story": doc.story,
            "level": level,
            "artifact_path": doc.path,
            "base_digest": digest,
            "final_digest": digest,
            "rounds": 1,
            "outcome": "exhausted",
        }
    )
    return ReviewRecord(
        f"{level}-{content}",
        ValidatedReview(
            ReconstructedReview(manifest, doc.raw, doc.raw, (), ()),
            level,
            "declared-manual",
        ),
    )


@pytest.fixture
def policy():
    value = tomllib.loads(settings_at("a" * 40))["review"]
    value["documents"].update(design=["sar", "spr", "xpr"], plan=["sar"])
    return ReviewPolicy.model_validate(value)


def test_each_level_must_review_the_same_final_content(policy):
    historic = (record("sar", "A"), record("spr", "B"), record("xpr", "C"))
    result = evaluate_acceptance(document("C"), policy, historic)
    assert result.outcome is LocalOutcome.REFUSED
    assert result.missing_levels == ("sar", "spr")

    complete = (*historic, record("sar", "C"), record("spr", "C"))
    result = evaluate_acceptance(document("C"), policy, complete)
    assert result.accepted
    assert result.review_refs == ("sar-C", "spr-C", "xpr-C")

    changed = evaluate_acceptance(document("D"), policy, complete)
    assert changed.missing_levels == ("sar", "spr", "xpr")
    assert changed.review_refs == ()
    assert (
        changed.canonical_digest
        == canonicalize(document("D").raw, DocumentSchema()).canonical_sha256
    )


def test_generated_metadata_preserves_the_exact_content_obligations(policy):
    doc = document("C")
    refreshed = rewrite_metadata(doc.raw, Metadata(status="Updated"))
    result = evaluate_acceptance(
        replace(doc, raw=refreshed),
        policy,
        (record("sar", "C"), record("spr", "C"), record("xpr", "C")),
    )
    assert result.accepted
    assert (
        result.canonical_digest
        == canonicalize(doc.raw, DocumentSchema()).canonical_sha256
    )
    assert refreshed != doc.raw


@pytest.mark.parametrize(
    "coordinates",
    [
        {"story": 23, "path": ".aitm/stories/000/23/design/current.md"},
        {"role": "plan", "path": PLAN_PATH},
        {"role": "plan"},
        {"path": ".aitm/stories/000/16/design/different.md"},
    ],
    ids=[
        "another-story",
        "parent-plan-role",
        "different-role-at-same-path",
        "another-path",
    ],
)
def test_design_coverage_requires_the_exact_own_document(policy, coordinates):
    result = evaluate_acceptance(
        document("C"),
        policy,
        (record("sar", "C", **coordinates), record("spr", "C"), record("xpr", "C")),
    )
    assert result.missing_levels == ("sar",)


def test_a_review_with_disallowed_assurance_cannot_cover_its_level(policy):
    sar = record("sar", "C")
    sar = replace(sar, review=replace(sar.review, assurance="independently-attested"))
    result = evaluate_acceptance(
        document("C"), policy, (sar, record("spr", "C"), record("xpr", "C"))
    )
    assert result.missing_levels == ("sar",)


@pytest.mark.parametrize(
    "fields",
    [
        {"design": ()},
        {"binding": "sequence"},
        {"design_coverage": "parent-plan-section"},
    ],
    ids=["empty-required-levels", "unsupported-binding", "unsupported-design-coverage"],
)
def test_policy_must_explicitly_select_supported_coverage(policy, fields):
    policy = policy.model_copy(
        update={"documents": policy.documents.model_copy(update=fields)}
    )
    result = evaluate_acceptance(document("C"), policy, ())
    assert result.outcome is LocalOutcome.UNAVAILABLE
    assert not result.accepted


def test_round_cap_cannot_cover_a_required_level(policy):
    sar = record("sar", "C")
    capped = replace(
        sar.review.record,
        manifest=sar.review.record.manifest.model_copy(update={"outcome": "round-cap"}),
    )
    result = evaluate_acceptance(
        document("C"),
        policy,
        (
            replace(sar, review=replace(sar.review, record=capped)),
            record("spr", "C"),
            record("xpr", "C"),
        ),
    )
    assert result.missing_levels == ("sar",)


def test_committed_authority_does_not_waive_missing_review_without_a_grant(policy):
    definition = policy.model_dump(by_alias=True)
    definition["exceptions"] = {
        "enabled": True,
        "authority": "review-board",
        "scope": "exact-document-digest",
        "waived_requirement": "explicit",
        "rationale": "required",
        "validity": "bounded",
    }
    result = evaluate_acceptance(
        document("C"), ReviewPolicy.model_validate(definition), (record("xpr", "C"),)
    )
    assert result.outcome is LocalOutcome.REFUSED
    assert result.missing_levels == ("sar", "spr")


@pytest.mark.parametrize(
    ("port", "outcome"),
    [
        (None, LocalOutcome.UNAVAILABLE),
        (lambda *_: ApplicabilityResult("stale"), LocalOutcome.REFUSED),
        (lambda *_: ApplicabilityResult("current"), LocalOutcome.UNAVAILABLE),
    ],
    ids=["missing", "stale", "unqualified"],
)
def test_plan_entry_requires_typed_current_applicability_before_acceptance(
    policy, port, outcome
):
    doc = document("C")
    graduation = loads(graduated())
    graduation["data"].update(source_kind="plan-entry", parent=10)
    event_path = story_event_path(doc.story)
    raw = dumps(graduation).encode() + b"\n"
    backend = MemoryBackend({doc.path: doc.raw, event_path: raw})
    before = backend.snapshot()
    context = ReviewContext(
        backend,
        before,
        OperationOwner(actor=EventActor(kind="tool", harness="test")),
        "c" * 64,
        "accept-test",
        "2026-11-27T12:30:00Z",
        backend.transact,
    )
    result = accept_document(
        "design",
        (record("sar", "C"), record("spr", "C"), record("xpr", "C")),
        doc,
        policy,
        context=context,
        proof_paths=(),
        applicability=port,
    )
    assert result.command.local is outcome
    assert backend.snapshot() == before
    assert backend.read(before, (event_path,))[event_path] == raw


def with_design(raw, policy_digest):
    design = document("Own design")
    identity = canonicalize(design.raw, DocumentSchema())
    accepted = loads(raw) | dict(
        type="core.doc.accepted",
        sequence=2,
        id="own-design",
        operation_id="accept-design",
        prior_log_digest=sha256(raw).hexdigest(),
        data=dict(
            role="design",
            path=design.path,
            canonical_version="aitm.authored-content/v1",
            canonical_digest=identity.canonical_sha256,
            raw_digest=identity.raw_sha256,
            review_refs=["design-review"],
            levels=["sar", "spr", "xpr"],
            policy_digest=policy_digest,
            source_planning_sha="e" * 40,
            plan_generation=1,
        ),
    )
    return raw + dumps(accepted).encode() + b"\n"


@pytest.mark.parametrize("collision", [False, True], ids=["retained", "collision"])
def test_identity_mapping_is_pinned_and_retained_with_acceptance(policy, collision):
    coordinates = {"path": PLAN_PATH, "role": "plan"}
    plan = document("C", **coordinates)
    sar = record("sar", "C", **coordinates)
    initial_log = with_design(graduated(), "c" * 64)
    event_path = story_event_path(plan.story)
    root = PurePosixPath(event_path).parent
    manifest_path = f"{root}/evidence/reviews/{sar.record_id}/review-manifest.md"
    manifest = sar.review.record.manifest.model_dump_json(by_alias=True).encode()
    sar = replace(
        sar,
        review=replace(
            sar.review,
            record=replace(
                sar.review.record,
                originals=(Original("review-manifest.md", manifest),),
            ),
        ),
    )
    digest = canonicalize(plan.raw, DocumentSchema()).canonical_sha256
    stamped = "2026-11-27T12:00:00Z"
    completed = {
        "v": 1,
        "id": "review-completed",
        "operation_id": "complete",
        "ts": stamped,
        "type": "core.doc-review.completed",
        "story": plan.story,
        "actor": {"kind": "tool"},
        "sequence": 3,
        "prior_log_digest": sha256(initial_log).hexdigest(),
        "data": {
            "record_id": sar.record_id,
            "path": plan.path,
            "level": "sar",
            "rounds": 1,
            "outcome": "exhausted",
            "base_digest": digest,
            "final_digest": digest,
            "started_at": None,
            "ended_at": stamped,
            "manifest_path": manifest_path,
        },
    }
    mapping = b'{  "evidence": "fixture" ,  "bindings": [] }\n'
    mapping_digest = sha256(mapping).hexdigest()
    mapping_path = f"{root}/evidence/review-identities/{mapping_digest}.json"
    files = {
        event_path: initial_log + dumps(completed).encode() + b"\n",
        plan.path: plan.raw,
        DESIGN_PATH: document("Own design").raw,
        manifest_path: manifest,
    }
    if collision:
        files[mapping_path] = b"corrupt existing mapping"
    backend = MemoryBackend(
        files,
        ports=ServicePorts(
            write_authorization=lambda *_: WriteAuthorization(
                allowed=True, origin=AuthorityOrigin.FIXTURE
            )
        ),
    )
    memory_snapshot = backend.snapshot()
    snapshot = replace(memory_snapshot, revision="f" * 40)

    class PinnedView:
        def snapshot(self):
            return snapshot

        def read(self, pinned, paths):
            assert pinned == snapshot
            return backend.read(memory_snapshot, paths)

    def publish(operation, pinned):
        assert pinned == snapshot
        assert mapping_path in {
            item.path for item in operation.change.read_set if item.digest is None
        }
        assert loads(operation.intent.payload)["identity_mapping"] == {
            "path": mapping_path,
            "sha256": mapping_digest,
            "legacy_session_namespace": "terminal / Codex",
        }
        return backend.transact(operation, memory_snapshot)

    context = ReviewContext(
        PinnedView(),
        snapshot,
        OperationOwner(actor=EventActor(kind="tool", harness="test")),
        "c" * 64,
        "accept-test",
        "2026-11-27T12:30:00Z",
        publish,
    )

    def accept(pinned):
        return accept_document(
            "plan",
            (sar,),
            plan,
            policy,
            context=pinned,
            proof_paths=(manifest_path,),
            identity_mapping=mapping,
            legacy_session_namespace="terminal / Codex",
        )

    result = accept(context)
    if collision:
        assert result.command.local is LocalOutcome.CONFLICT
        assert backend.read(memory_snapshot, (event_path, mapping_path)) == {
            path: files[path] for path in (event_path, mapping_path)
        }
        return
    assert result.command.local is LocalOutcome.COMPLETED
    saved = backend.read(result.snapshot, (event_path, mapping_path))
    assert saved[mapping_path] == mapping
    acceptance = loads(saved[event_path].splitlines()[-1])
    assert acceptance["type"] == "core.doc.accepted"
    assert acceptance["data"]["review_refs"] == [
        manifest_path,
        f"{mapping_path}#legacy_session_namespace=terminal+%2F+Codex",
    ]

    missing = MemoryBackend({**files, event_path: saved[event_path]})
    backend = missing
    memory_snapshot = missing.snapshot()
    snapshot = replace(memory_snapshot, revision="1" * 40)
    result = accept(replace(context, snapshot=snapshot, operation_id="retry"))
    assert result.command.local is LocalOutcome.CONFLICT


@pytest.mark.parametrize(
    "case", ["unauthored path", "empty identity", "conflicting identity"]
)
def test_acceptance_rejects_unauthored_targets_and_ambiguous_review_identities(
    policy, case
):
    doc = document("reviewed")
    first = record("sar", "reviewed")
    records = (first,)
    if case == "unauthored path":
        doc = replace(doc, path=".aitm/stories/000/17/design/other.md")
        reason = "authored design or plan of this story"
    else:
        reason = "review record identity is empty or conflicting"
        if case == "empty identity":
            records = (replace(first, record_id="  "),)
        else:
            records = (
                first,
                replace(record("sar", "different"), record_id=first.record_id),
            )
    result = evaluate_acceptance(doc, policy, records)
    assert result.outcome == LocalOutcome.INTEGRITY_ERROR
    assert result.reason is not None and reason in result.reason


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("completion absent", "matching retained review completion"),
        ("malformed identity", "invalid review capsule identity"),
        ("outside manifest", "manifest is outside its capsule"),
        ("duplicate originals", "review originals overlap"),
        ("original manifest absent", "lacks its original manifest"),
        ("wrong response digest", "response disagrees with retained turn provenance"),
    ],
)
def test_review_proofs_retain_only_exact_capsule_and_turn_bytes(policy, case, message):
    from types import SimpleNamespace

    from aitm_core.reviews.acceptance import _proofs

    coordinates = {"path": PLAN_PATH, "role": "plan"}
    doc = document("reviewed", **coordinates)
    item = record("sar", "reviewed", **coordinates)
    if case == "malformed identity":
        item = replace(item, record_id="capsule/other")
    evaluation = evaluate_acceptance(doc, policy, (item,))
    directory = f".aitm/stories/000/16/evidence/reviews/{item.record_id}"
    manifest_path = f"{directory}/review-manifest.md"
    manifest = Original("review-manifest.md", b"manifest")
    response = Original("response.md", b"response")
    originals = (manifest, response)
    if case == "duplicate originals":
        originals += (manifest,)
    elif case == "original manifest absent":
        originals = (response,)
    item = replace(
        item,
        review=replace(
            item.review, record=replace(item.review.record, originals=originals)
        ),
    )
    completion = SimpleNamespace(
        level="sar",
        path=doc.path,
        outcome="exhausted",
        rounds=1,
        base_digest=evaluation.canonical_digest,
        final_digest=evaluation.canonical_digest,
        manifest_path="foreign/manifest.md"
        if case == "outside manifest"
        else manifest_path,
    )
    turn = SimpleNamespace(
        response_path=f"{directory}/response.md", source_digest="f" * 64
    )
    entry = SimpleNamespace(completion=completion, turns={1: turn})
    retained = {} if case == "completion absent" else {item.record_id: entry}
    with pytest.raises(ValueError, match=message):
        _proofs(doc, retained, evaluation, (item,))


@pytest.mark.parametrize(
    ("case", "outcome", "reason"),
    [
        ("wrong role", LocalOutcome.INTEGRITY_ERROR, "role differs"),
        ("authored content moved", LocalOutcome.CONFLICT, "authored document changed"),
        ("missing event log", LocalOutcome.UNAVAILABLE, "event stream is unavailable"),
        (
            "uninitialized story",
            LocalOutcome.INTEGRITY_ERROR,
            "requires an initialized story",
        ),
        (
            "legacy mapping absent",
            LocalOutcome.INTEGRITY_ERROR,
            "requires retained identity mapping",
        ),
        ("review input moved", LocalOutcome.CONFLICT, "acceptance inputs changed"),
        ("missing proof", LocalOutcome.UNAVAILABLE, "acceptance proof is unavailable"),
        (
            "changed applicability",
            LocalOutcome.CONFLICT,
            "applicability inputs changed",
        ),
        ("read port unavailable", LocalOutcome.UNAVAILABLE, "review-store"),
    ],
)
def test_acceptance_checks_retained_read_set_before_publishing(
    policy, case, outcome, reason, monkeypatch
):
    from types import SimpleNamespace

    from aitm_core.models.operations import ReadExpectation
    from aitm_core.reviews import acceptance
    from aitm_core.services import UnavailablePort

    doc = document("reviewed", role="plan", path=PLAN_PATH)
    item = record("sar", "reviewed", role="plan", path=PLAN_PATH)
    story_log = story_event_path(doc.story)
    proof_path = ".aitm/stories/000/16/evidence/reviews/proof/review-manifest.md"
    original = b"reviewed proof"
    raw_log = graduated()
    if case == "changed applicability":
        first = loads(raw_log)
        first["data"].update(source_kind="plan-entry", parent=10)
        raw_log = dumps(first).encode() + b"\n"
    elif case == "uninitialized story":
        raw_log = b""
    if raw_log:
        raw_log = with_design(raw_log, "a" * 64)
    snapshot = SimpleNamespace(revision="f" * 40)
    reads = []

    def read(basis, paths):
        assert basis is snapshot
        reads.append(paths)
        if case == "read port unavailable":
            raise UnavailablePort("review-store")
        content = {
            DESIGN_PATH: document("Own design").raw,
            doc.path: b"older content" if case == "authored content moved" else doc.raw,
            story_log: None if case == "missing event log" else raw_log,
            proof_path: b"unreviewed replacement"
            if case == "review input moved"
            else None,
            "entry.json": b"changed applicability evidence",
        }
        return {path: content[path] for path in paths}

    context = ReviewContext(
        SimpleNamespace(read=read),
        snapshot,
        OperationOwner(actor=EventActor(kind="tool", harness="test")),
        "a" * 64,
        "accept-read-set",
        "2026-11-27T12:30:00Z",
        lambda *_: pytest.fail("unqualified document acceptance reached publication"),
    )
    monkeypatch.setattr(
        acceptance,
        "_proofs",
        lambda *_: (
            (),
            {proof_path: original} if case == "review input moved" else {},
        ),
    )
    cases_requiring_proof = {"missing proof", "review input moved"}
    result = accept_document(
        "design" if case == "wrong role" else "plan",
        (item,),
        doc,
        policy,
        context=context,
        proof_paths=(proof_path,) if case in cases_requiring_proof else (),
        applicability=lambda *_: ApplicabilityResult(
            "current", (ReadExpectation(path="entry.json", digest="e" * 64),)
        ),
        legacy_session_namespace="terminal"
        if case == "legacy mapping absent"
        else None,
    )
    assert result.command.local == outcome and reason in result.reason
    if case == "wrong role":
        assert not reads
