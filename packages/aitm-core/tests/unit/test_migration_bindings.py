"""Exact legacy snapshot binding from injected immutable source files."""

import hashlib
import json

import pytest

from aitm_core.migration import bindings
from aitm_core.models.migration import (
    LegacyOccurrence,
    MappedLegacyEvent,
    MappedRecords,
)

STORY = ".aitm/stories/000/1"
DOCUMENT = f"{STORY}/design/architecture.md"
ARCHIVE = f"{STORY}/evidence/migration"
DOCUMENT_RAW = (
    b"---\nschema: aitm.doc/v0\nstory: 1\nrole: design\n"
    b"status: previous generated value\n---\n# Original design\n"
)
TIMESTAMP = "2026-11-09T01:23:45.000012+00:00"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def mapped(*events):
    return MappedRecords(
        stories=(),
        events=events,
        dependencies=(),
        parentage=(),
        issuance_aliases=(),
        opaque=(),
        blockers=(),
    )


def event(data, *, kind="core.doc.accepted", line=7):
    return MappedLegacyEvent(
        identity=f"legacy:{line}",
        story=1,
        event_type=kind,
        occurred_at=TIMESTAMP,
        actor=None,
        origin=LegacyOccurrence(
            path=f"{STORY}/events.jsonl", line=line, raw_digest="d" * 64
        ),
        data=data,
    )


def facts(files):
    return [json.loads(raw) for path, raw in files.items() if path.endswith(".json")]


def test_copies_exact_bytes_and_preserves_unknown_review_levels():
    claimed = "sha256:" + digest(DOCUMENT_RAW)
    data = {
        "path": DOCUMENT,
        "role": "design",
        "raw_digest": claimed,
        "review": "design/review.md",
        "canonical_digest": "sha256:" + "a" * 64,
        "canonicalizer_version": "historical/v0",
    }
    review = f"{STORY}/design/review.md"
    result = bindings.preserve_accepted_bindings(
        mapped(event(data)), {DOCUMENT: DOCUMENT_RAW, review: b"SAR claimed in prose"}
    )

    snapshot = f"{ARCHIVE}/snapshots/{digest(DOCUMENT_RAW)}.md"
    assert result[snapshot] == DOCUMENT_RAW
    [fact] = facts(result)
    assert fact["snapshot_path"] == snapshot
    assert fact["snapshot_status"] == "verified"
    assert fact["acceptance"] == "historical-only"
    assert fact["legacy_canonical_digest"] == data["canonical_digest"]
    assert fact["legacy_canonical_version"] == "historical/v0"
    assert fact["mapped_content"]["schema_version"] == "aitm.authored-content/v1"
    assert fact["occurred_at"] == TIMESTAMP
    assert fact["origin"]["line"] == 7
    [proof] = fact["proofs"]
    assert proof["source_path"] == review
    assert proof["source_raw_digest"] == digest(b"SAR claimed in prose")
    assert proof["level"] is None
    assert proof["status"] == "unresolved"


def test_later_document_and_missing_evidence_remain_unresolved():
    result = bindings.preserve_accepted_bindings(
        mapped(
            event(
                {
                    "path": DOCUMENT,
                    "role": "design",
                    "raw_digest": digest(DOCUMENT_RAW),
                    "review_manifest": "design/missing.md",
                }
            )
        ),
        {DOCUMENT: DOCUMENT_RAW.replace(b"Original design", b"Later draft")},
    )

    assert not any("/snapshots/" in path for path in result)
    [fact] = facts(result)
    assert fact["snapshot_status"] == "unresolved"
    assert fact["source_raw_digest"] != fact["declared_raw_digest"]
    assert fact["proofs"][0]["source_raw_digest"] is None
    assert fact["acceptance"] == "unresolved"


def test_refuses_cross_story_document_even_when_the_bytes_match():
    another_story = ".aitm/stories/000/2/design/architecture.md"
    record = event({"path": another_story, "raw_digest": digest(DOCUMENT_RAW)})
    with pytest.raises(ValueError, match="story scope"):
        bindings.preserve_accepted_bindings(
            mapped(record), {another_story: DOCUMENT_RAW}
        )


def test_refuses_hash_disagreement_for_an_exact_declared_blob():
    git_blob = hashlib.sha1(
        f"blob {len(DOCUMENT_RAW)}\0".encode() + DOCUMENT_RAW, usedforsecurity=False
    ).hexdigest()
    record = event(
        {
            "path": DOCUMENT,
            "raw_digest": "a" * 64,
            "artifact_blob": git_blob,
        }
    )
    with pytest.raises(ValueError, match="digest"):
        bindings.preserve_accepted_bindings(mapped(record), {DOCUMENT: DOCUMENT_RAW})


def portable_bundle(level, target):
    folder = f"{STORY}/design/reviews/{level}"
    manifest = f"{folder}/review-manifest.md"
    identity = {"story": 1, "artifact_path": DOCUMENT, "level": level}
    base = "sha256:" + digest(DOCUMENT_RAW)
    final = "sha256:" + digest(target)

    def frontmatter(fields):
        return b"---\n" + json.dumps(identity | fields).encode() + b"\n---\n"

    filename = DOCUMENT.encode()
    create = (
        b"diff --git a/" + filename + b" b/" + filename + b"\n"
        b"new file mode 100644\n--- /dev/null\n+++ b/"
        + filename
        + b"\n@@ -0,0 +1,7 @@\n"
        + b"".join(b"+" + line for line in DOCUMENT_RAW.splitlines(keepends=True))
    )
    patch = (
        b"diff --git a/"
        + filename
        + b" b/"
        + filename
        + b"\n--- a/"
        + filename
        + b"\n+++ b/"
        + filename
        + b"\n@@ -7 +7 @@\n-# Original design\n+"
        + target.splitlines(keepends=True)[-1]
    )
    return manifest, {
        manifest: frontmatter(
            {
                "schema": "aitm.review-manifest/v0",
                "outcome": "exhausted",
                "base_digest": base,
                "final_digest": final,
                "rounds": 1,
            }
        ),
        f"{folder}/patch-000.diff": create,
        f"{folder}/patch-001.diff": patch,
        f"{folder}/reviewer-response-1.md": frontmatter(
            {
                "schema": "aitm.review-response/v0",
                "role": "reviewer",
                "round": 1,
                "artifact_digest": base,
            }
        ),
        f"{folder}/author-response-1.md": frontmatter(
            {
                "schema": "aitm.review-response/v0",
                "role": "author",
                "round": 1,
                "artifact_digest": final,
                "patch": "patch-001.diff",
            }
        ),
    }


def test_replays_each_portable_level_on_its_historical_bytes():
    sar = DOCUMENT_RAW.replace(b"Original design", b"SAR revision")
    spr = DOCUMENT_RAW.replace(b"Original design", b"SPR revision")
    sar_manifest, sar_bundle = portable_bundle("sar", sar)
    spr_manifest, spr_bundle = portable_bundle("spr", spr)
    record = event(
        {
            "path": DOCUMENT,
            "role": "design",
            "raw_digest": digest(spr),
            "review_manifests": [sar_manifest, spr_manifest],
        }
    )
    pinned = {DOCUMENT: b"New draft", **sar_bundle, **spr_bundle}
    result = bindings.preserve_accepted_bindings(mapped(record), pinned)

    assert result[f"{ARCHIVE}/snapshots/{digest(sar)}.md"] == sar
    assert result[f"{ARCHIVE}/snapshots/{digest(spr)}.md"] == spr
    [fact] = facts(result)
    assert fact["snapshot_status"] == "verified"
    assert fact["declared_raw_digest"] == digest(spr)
    assert {
        proof["level"]: proof["snapshot_raw_digest"] for proof in fact["proofs"]
    } == {
        "sar": digest(sar),
        "spr": digest(spr),
    }
    assert result == bindings.preserve_accepted_bindings(
        mapped(record), dict(reversed(tuple(pinned.items())))
    )


def test_rejects_portable_completion_that_disagrees_with_pinned_manifest():
    manifest, bundle = portable_bundle(
        "sar", DOCUMENT_RAW.replace(b"Original", b"Historical")
    )
    completion = event(
        {
            "doc": DOCUMENT,
            "level": "spr",
            "manifest": manifest,
            "final_digest": "sha256:" + "f" * 64,
            "outcome": "exhausted",
        },
        kind="core.doc-review.completed",
    )

    with pytest.raises(ValueError, match="completion.*manifest"):
        bindings.preserve_accepted_bindings(mapped(completion), bundle)


def test_incomplete_portable_proof_keeps_the_document_and_level_claim():
    manifest, bundle = portable_bundle(
        "xpr", DOCUMENT_RAW.replace(b"Original", b"Historical")
    )
    missing_patch = manifest.replace("review-manifest.md", "patch-001.diff")
    del bundle[missing_patch]
    completion = event(
        {
            "doc": DOCUMENT,
            "level": "xpr",
            "manifest": manifest,
            "final_digest": "sha256:"
            + digest(DOCUMENT_RAW.replace(b"Original", b"Historical")),
            "outcome": "exhausted",
        },
        kind="core.doc-review.completed",
    )
    result = bindings.preserve_accepted_bindings(mapped(completion), bundle)

    [fact] = facts(result)
    assert fact["snapshot_status"] == "unresolved"
    [proof] = fact["proofs"]
    assert proof["level"] == "xpr"
    assert proof["status"] == "unresolved"
    assert proof["source_raw_digest"] == digest(bundle[manifest])


def test_canonical_archive_keeps_original_misbucketed_story_path():
    origin = ".aitm/stories/001/203/events.jsonl"
    document = ".aitm/stories/001/203/plan/retained.md"
    raw = b"---\nschema: aitm.doc/v0\nstory: 203\nrole: plan\n---\n# Retained\n"
    shared_proof = ".aitm/stories/000/1/plan/other-proof.md"
    record = MappedLegacyEvent(
        identity="misbucketed",
        story=203,
        event_type="core.doc.accepted",
        occurred_at=TIMESTAMP,
        actor=None,
        origin=LegacyOccurrence(path=origin, line=3, raw_digest="d" * 64),
        data={
            "path": document,
            "role": "plan",
            "raw_digest": digest(raw),
            "review": shared_proof,
        },
    )

    result = bindings.preserve_accepted_bindings(
        mapped(record), {document: raw, shared_proof: b"Shared historical review"}
    )

    [fact] = facts(result)
    assert fact["source_path"] == document
    assert fact["origin"]["path"] == origin
    assert (
        result[f".aitm/stories/002/203/evidence/migration/snapshots/{digest(raw)}.md"]
        == raw
    )
    [proof] = fact["proofs"]
    assert proof["source_path"] == shared_proof
    assert proof["source_raw_digest"] == digest(b"Shared historical review")
    assert proof["level"] is None
    assert proof["status"] == "unresolved"


def test_portable_patch_replay_preserves_snapshot_when_turn_coverage_is_unknown():
    target = DOCUMENT_RAW.replace(b"Original", b"Historical")
    manifest, bundle = portable_bundle("xpr", target)
    del bundle[manifest.replace("review-manifest.md", "author-response-1.md")]
    del bundle[manifest.replace("review-manifest.md", "reviewer-response-1.md")]
    record = event(
        {
            "doc": DOCUMENT,
            "level": "xpr",
            "manifest": manifest,
            "final_digest": "sha256:" + digest(target),
            "outcome": "exhausted",
        },
        kind="core.doc-review.completed",
    )

    result = bindings.preserve_accepted_bindings(mapped(record), bundle)

    assert result[f"{ARCHIVE}/snapshots/{digest(target)}.md"] == target
    [fact] = facts(result)
    [proof] = fact["proofs"]
    assert proof["status"] == "verified-snapshot"
    assert proof["coverage"] == "unresolved"
    assert fact["acceptance"] == "historical-only"


def test_declared_acceptance_pins_only_explicit_levels_with_matching_evidence():
    manifest = f"{STORY}/design/reviews/acceptance.json"
    proof = f"{STORY}/design/reviews/sar.md"
    response = b"Original SAR response"
    assurance_record = {
        "schema": "aitm.declared-design-acceptance/v1",
        "issue": 1,
        "artifact": DOCUMENT,
        "raw_sha256": digest(DOCUMENT_RAW),
        "decision": "accepted",
        "review_policy": {"required": ["sar", "spr"], "assurance": "declared-session"},
        "reviews": {
            "sar": {
                "path": "sar.md",
                "sha256": digest(response),
                "verdict": "accepted",
            },
            "spr": {"path": "spr.md", "sha256": "f" * 64, "verdict": "accepted"},
        },
    }
    record = event(
        {
            "digest": "sha256:" + digest(DOCUMENT_RAW),
            "levels": ["sar", "spr"],
            "record": "design/reviews/acceptance.json",
            "assurance": "declared-session",
        },
        kind="core.design.accepted",
    )

    result = bindings.preserve_accepted_bindings(
        mapped(record),
        {
            manifest: json.dumps(assurance_record).encode(),
            DOCUMENT: DOCUMENT_RAW,
            proof: response,
        },
    )

    [fact] = facts(result)
    assert fact["source_path"] == DOCUMENT
    assert result[fact["snapshot_path"]] == DOCUMENT_RAW
    sources = {item["level"]: item for item in fact["proofs"]}
    assert sources["sar"]["source_raw_digest"] == digest(response)
    assert sources["sar"]["status"] == "verified-snapshot"
    assert sources["sar"]["coverage"] == "declared-session"
    assert sources["spr"]["source_raw_digest"] is None
    assert sources["spr"]["status"] == "unresolved"
    assert fact["acceptance"] == "historical-only"


def test_rejects_candidate_with_matching_raw_hash_but_conflicting_declared_git_blob():
    record = event(
        {
            "path": DOCUMENT,
            "raw_digest": digest(DOCUMENT_RAW),
            "artifact_blob": "f" * 40,
        }
    )
    with pytest.raises(ValueError, match="artifact blob"):
        bindings.preserve_accepted_bindings(mapped(record), {DOCUMENT: DOCUMENT_RAW})


def test_keeps_original_occurrence_precision_and_backfill_basis():
    record = event({"path": DOCUMENT, "raw_digest": digest(DOCUMENT_RAW)})
    source = {
        "v": 0,
        "ts": TIMESTAMP,
        "story": 1,
        "type": record.event_type,
        "data": record.data,
        "backfill": {"basis": "prior-submit", "submitted_at": None},
    }
    raw = json.dumps(source).encode() + b"\r\n"
    record = record.model_copy(
        update={
            "origin": LegacyOccurrence(
                path=record.origin.path,
                line=7,
                raw_digest=digest(raw),
            )
        }
    )
    [fact] = facts(
        bindings.preserve_accepted_bindings(
            mapped(record),
            {DOCUMENT: DOCUMENT_RAW, record.origin.path: b"\n" * 6 + raw},
        )
    )

    assert fact["origin"]["raw_digest"] == digest(raw)
    assert fact["occurred_at"] == TIMESTAMP
    assert fact["original_event"] == source


def architecture_review_turn(
    *,
    event_overrides=None,
    source_overrides=None,
    backfill_source=None,
    occurred_at=TIMESTAMP,
):
    response = f"{STORY}/design/reviews/xpr/reviewer-response-1.md"
    start = "2026-11-09T01:23:01.123456+00:00"
    document_digest = "sha256:" + digest(DOCUMENT_RAW)
    data = {
        "doc": DOCUMENT,
        "level": "xpr",
        "round": 1,
        "role": "reviewer",
        "response": response,
        "input_digest": document_digest,
        "started_at": start,
        "submitted_at": occurred_at,
        "start_basis": "recorded",
    } | (event_overrides or {})
    record = event(data, kind="core.doc-review.submitted").model_copy(
        update={"occurred_at": occurred_at}
    )
    envelope = {
        "v": 0,
        "ts": occurred_at,
        "story": 1,
        "type": record.event_type,
        "data": record.data,
        "backfill": {"source": backfill_source or response},
    }
    raw_row = json.dumps(envelope).encode() + b"\n"
    record = record.model_copy(
        update={
            "origin": LegacyOccurrence(
                path=record.origin.path,
                line=7,
                raw_digest=digest(raw_row),
            )
        }
    )
    source = {
        "schema": "aitm.review-response/v0",
        "artifact_path": DOCUMENT,
        "artifact_digest": document_digest,
        "story": 1,
        "level": "xpr",
        "round": 1,
        "role": "reviewer",
        "started_at": start,
        "submitted_at": occurred_at,
    } | (source_overrides or {})
    raw_response = b"---\n" + json.dumps(source).encode() + b"\n---\n"
    files = {
        record.origin.path: b"\n" * 6 + raw_row,
        DOCUMENT: DOCUMENT_RAW,
        response: raw_response,
    }
    return record, files, response


def test_reconciles_backfilled_review_turn_to_pinned_response_bytes():
    record, files, response = architecture_review_turn(
        event_overrides={"response_sha256": None}
    )
    [fact] = facts(bindings.preserve_accepted_bindings(mapped(record), files))

    assert fact["turn"]["response_path"] == response
    assert fact["turn"]["response_raw_digest"] == digest(files[response])
    assert fact["turn"]["backfill_source_path"] == response
    assert fact["turn"]["backfill_source_raw_digest"] == digest(files[response])
    assert fact["turn"]["status"] == "reconciled"
    assert fact["turn"]["start_basis"] == "recorded"
    assert fact["turn"]["source_submitted_at"] == TIMESTAMP
    assert fact["turn"]["unresolved"] == []
    assert fact["acceptance"] == "unresolved"
    assert fact["snapshot_path"] is None


@pytest.mark.parametrize(
    ("event_overrides", "source_overrides", "different_source", "missing", "reason"),
    [
        ({}, {}, True, False, "backfill-source-mismatch"),
        ({}, {}, False, True, "response-unavailable"),
        (
            {"submitted_at": "2026-11-09T01:23:46+00:00"},
            {},
            False,
            False,
            "submission-time-mismatch",
        ),
        (
            {"started_at": "2026-11-09T01:23:02+00:00"},
            {},
            False,
            False,
            "start-time-mismatch",
        ),
        ({"start_basis": "claim"}, {}, False, False, "start-basis-unavailable"),
        (
            {"input_digest": "sha256:" + "f" * 64},
            {},
            False,
            False,
            "artifact-digest-mismatch",
        ),
        ({"response_sha256": "f" * 64}, {}, False, False, "response-digest-mismatch"),
        ({}, {"role": "author"}, False, False, "response-identity-mismatch"),
    ],
)
def test_incomplete_or_contradictory_backfilled_turn_remains_unresolved(
    event_overrides,
    source_overrides,
    different_source,
    missing,
    reason,
):
    alternate = f"{STORY}/design/reviews/xpr/wrong-response.md"
    record, files, response = architecture_review_turn(
        event_overrides=event_overrides,
        source_overrides=source_overrides,
        backfill_source=alternate if different_source else None,
    )
    if different_source:
        files[alternate] = b"Changed source pointer"
    if missing:
        del files[response]
    [fact] = facts(bindings.preserve_accepted_bindings(mapped(record), files))

    assert fact["turn"]["status"] == "unresolved"
    assert reason in fact["turn"]["unresolved"]
    if different_source:
        assert fact["turn"]["backfill_source_raw_digest"] == digest(files[alternate])
    assert fact["acceptance"] == "unresolved"


@pytest.mark.parametrize(
    "aliases",
    [
        {"canonical_digest": "sha256:" + "a" * 64, "canonical_sha256": "b" * 64},
        {
            "canonicalizer_version": "historical/v0",
            "canonical_schema": "aitm.authored-content/v1",
        },
    ],
)
def test_refuses_conflicting_canonical_claim_aliases(aliases):
    record = event({"path": DOCUMENT, "raw_digest": digest(DOCUMENT_RAW)} | aliases)
    with pytest.raises(ValueError, match="conflicting.*canonical"):
        bindings.preserve_accepted_bindings(mapped(record), {DOCUMENT: DOCUMENT_RAW})


def test_equivalent_canonical_aliases_retain_historical_spelling():
    value = "a" * 64
    record = event(
        {
            "path": DOCUMENT,
            "raw_digest": digest(DOCUMENT_RAW),
            "canonical_digest": "sha256:" + value,
            "canonical_sha256": value,
            "canonicalizer_version": "historical/v0",
            "canonical_schema": "historical/v0",
        }
    )
    [fact] = facts(
        bindings.preserve_accepted_bindings(mapped(record), {DOCUMENT: DOCUMENT_RAW})
    )

    assert fact["legacy_canonical_digest"] == "sha256:" + value
    assert fact["legacy_canonical_version"] == "historical/v0"


@pytest.mark.parametrize(
    ("source_claim", "reason"),
    [
        ({}, None),
        ({"start_basis": "recorded"}, "start-basis-mismatch"),
        ({"start_source": "author-response-7.md"}, "start-source-mismatch"),
        ({"start_source_digest": "sha256:" + "f" * 64}, "start-source-digest-mismatch"),
    ],
)
def test_reconciles_prior_submit_only_when_response_agrees_with_pinned_predecessor(
    source_claim,
    reason,
):
    record, files, response = architecture_review_turn(
        event_overrides={"round": 2, "start_basis": "prior-submit"},
        source_overrides={"round": 2, "started_at": "2026-11-09T01:00:00Z"}
        | source_claim,
    )
    preceding = response.replace("reviewer-response-1.md", "author-response-1.md")
    headers = {
        "schema": "aitm.review-response/v0",
        "artifact_path": DOCUMENT,
        "artifact_digest": "sha256:" + digest(DOCUMENT_RAW),
        "story": 1,
        "level": "xpr",
        "round": 1,
        "role": "author",
        "submitted_at": record.data["started_at"],
    }
    files[preceding] = b"---\n" + json.dumps(headers).encode() + b"\n---\n"

    [fact] = facts(bindings.preserve_accepted_bindings(mapped(record), files))

    expected_status = "reconciled" if reason is None else "unresolved"
    assert fact["turn"]["status"] == expected_status
    if reason is not None:
        assert reason in fact["turn"]["unresolved"]
    assert fact["turn"]["start_source_path"] == preceding
    assert fact["turn"]["start_source_raw_digest"] == digest(files[preceding])
    assert fact["turn"]["source_started_at"] == "2026-11-09T01:00:00Z"


@pytest.mark.parametrize(
    ("start", "expected"),
    [
        ("2026-11-09T01:23:45.000012008Z", "unresolved"),
        ("2026-11-09T01:23:45.0000120070+00:00", "reconciled"),
        ("2026-11-09T01:23:45.000012006Z", "reconciled"),
    ],
)
def test_start_cannot_follow_submission_even_below_microsecond_precision(
    start, expected
):
    record, files, _ = architecture_review_turn(
        occurred_at="2026-11-09T01:23:45.000012007Z",
        event_overrides={"started_at": start},
        source_overrides={"started_at": start},
    )
    [fact] = facts(bindings.preserve_accepted_bindings(mapped(record), files))

    assert fact["turn"]["status"] == expected
    if expected == "unresolved":
        assert "start-follows-submission" in fact["turn"]["unresolved"]


def test_backfilled_completion_marks_alternative_manifest_source_unresolved():
    target = DOCUMENT_RAW.replace(b"Original", b"Historical")
    manifest, bundle = portable_bundle("xpr", target)
    source = manifest.replace("review-manifest.md", "alternate-manifest.md")
    bundle[source] = b"Unrelated record"
    record = event(
        {
            "doc": DOCUMENT,
            "level": "xpr",
            "manifest": manifest,
            "final_digest": digest(target),
            "outcome": "exhausted",
        },
        kind="core.doc-review.completed",
    )
    raw = (
        json.dumps(
            {
                "v": 0,
                "ts": TIMESTAMP,
                "story": 1,
                "type": record.event_type,
                "data": record.data,
                "backfill": {"source": source},
            }
        ).encode()
        + b"\n"
    )
    record = record.model_copy(
        update={
            "origin": LegacyOccurrence(
                path=record.origin.path,
                line=7,
                raw_digest=digest(raw),
            )
        }
    )
    bundle[record.origin.path] = b"\n" * 6 + raw

    [fact] = facts(bindings.preserve_accepted_bindings(mapped(record), bundle))

    assert fact["snapshot_status"] == "verified"
    assert fact["completion_backfill"]["status"] == "unresolved"
    assert "backfill-source-mismatch" in fact["completion_backfill"]["unresolved"]
    assert fact["completion_backfill"]["source_raw_digest"] == digest(bundle[source])
