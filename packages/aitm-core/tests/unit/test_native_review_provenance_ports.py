"""Verify native review provenance from controlled byte and clock observations."""

import json
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.reviews import native
from aitm_core.reviews.anchors import SourceReference, SubmittedTurn, TimingAnchor
from aitm_core.reviews.portable import Original, PortableResponse, ReviewError

REVIEW = "review-exact"
MANIFEST = f"native/{REVIEW}-review-manifest.md"
START = "a" * 40
REVISION = "b" * 40
BLOB = "c" * 40
DIGEST = "sha256:" + "d" * 64
REVIEWER = f"native/{REVIEW}-reviewer.md"
AUTHOR = f"native/{REVIEW}-author.md"
DOC = "design.md"
SUBMITTED = "2026-12-06T10:00:10Z"
PREVIOUS = "2026-12-06T10:00:00Z"
AGENT = {
    "host": "fixture",
    "provider": "provider",
    "model_id": "model",
    "session_fingerprint": DIGEST,
}


def manifest_document():
    return {
        "schema": "ai-peer-review.manifest/v1",
        "review_id": REVIEW,
        "status": "accepted",
        "commit_mode": "normal",
        "acceptance_basis": "reviewer-consensus",
        "authority_assurance": "unavailable",
        "artifact_path": DOC,
        "startup_commit": START,
        "final_commit": START,
        "runtime": {"classification": "XPR"},
        "artifact_history": [
            {"path": DOC, "blob": BLOB, "digest": DIGEST, "commit": START, "turn": 0}
        ],
        "turns": [
            {
                "turn": 1,
                "decision": "accepted",
                "finding_ids": [],
                "reviewer_response": {"path": REVIEWER, "digest": DIGEST},
                "author_response": None,
                "artifact": None,
                "commit": None,
            },
        ],
    }


def manifest_original(data, name=MANIFEST):
    return Original(name, f"# Review\n```json\n{json.dumps(data)}\n```\n".encode())


def response_original(role="reviewer", *, decision="accepted", **overrides):
    values = {
        "schema": "ai-peer-review.response/v1",
        "review_id": REVIEW,
        "role": role,
        "turn": 1,
        "commit_mode": "normal",
        "authority_assurance": "unavailable",
        "artifact_path": DOC,
        "artifact_commit": START,
        "artifact_blob": BLOB,
        "artifact_digest": DIGEST,
        "agent": AGENT,
        "submitted_at": SUBMITTED,
        "finding_ids": [],
        "answered_finding_ids": [],
    } | overrides
    raw = "---\n" + "\n".join(
        f"{key}: {json.dumps(value)}" for key, value in values.items()
    )
    raw += f"\n---\n## Decision\n\n{decision}\n"
    return Original(REVIEWER if role == "reviewer" else AUTHOR, raw.encode())


@pytest.mark.parametrize(
    ("mode", "message"),
    [
        ("duplicate-json", "unaccepted native manifest"),
        ("empty-json", "requires one public JSON block"),
        ("duplicate-original", "duplicate native original"),
        ("missing-manifest", "expected exactly one"),
        ("mismatched-filename", "filename conflicts"),
        ("broken-lineage", "revision lineage conflicts"),
        ("unordered-turn", "ordered consensus"),
        ("consensus-outgoing", "consensus cannot contain"),
        ("missing-response", "missing or ambiguous native original"),
        ("wrong-hash", "native response hash mismatch"),
        ("no-frontmatter", "missing native protected frontmatter"),
        ("wrong-decision", "response disagrees with the manifest decision"),
        ("wrong-commit", "response input disagrees"),
        ("wrong-findings", "reviewer findings conflict"),
    ],
)
def test_native_mapping_refuses_malformed_or_unbound_artifact_lineage(mode, message):
    data = manifest_document()
    turn = data["turns"][0]
    response = response_original()
    if mode == "broken-lineage":
        data["artifact_history"][0]["commit"] = REVISION
    elif mode == "unordered-turn":
        turn["turn"] = 2
    elif mode == "consensus-outgoing":
        turn["commit"] = REVISION
    elif mode == "wrong-decision":
        response = response_original(decision="revisions-requested")
    elif mode == "wrong-commit":
        response = response_original(artifact_commit=REVISION)
    elif mode == "wrong-findings":
        response = response_original(finding_ids=["F1"])
    elif mode == "no-frontmatter":
        response = replace(response, raw=b"# No protected frontmatter\n")
    if mode != "wrong-hash":
        turn["reviewer_response"]["digest"] = response.raw_digest
    name = (
        "native/review-different-review-manifest.md"
        if mode == "mismatched-filename"
        else MANIFEST
    )
    manifest = manifest_original(data, name)
    if mode == "empty-json":
        manifest = replace(manifest, raw=b"# No protected JSON\n")
    elif mode == "duplicate-json":
        manifest = replace(
            manifest,
            raw=manifest.raw.replace(
                b'{"schema":', b'{"review_id":"review-other","schema":', 1
            ),
        )
    originals = (manifest, response)
    if mode == "duplicate-original":
        originals += (response,)
    elif mode == "missing-manifest":
        originals = (response,)
    elif mode == "missing-response":
        originals = (manifest,)

    with pytest.raises(ReviewError, match=message):
        native.map_native(originals)


@pytest.mark.parametrize("mode", ["no-outgoing-response", "author-wrong-answer"])
def test_nonfinal_turn_must_bind_outgoing_revision_and_author_answers(mode):
    data = manifest_document()
    outgoing = {"path": DOC, "blob": BLOB, "digest": DIGEST}
    data["artifact_history"].append(outgoing | {"turn": 1, "commit": REVISION})
    data["final_commit"] = REVISION
    reviewer = response_original(decision="revisions-requested", finding_ids=["F1"])
    author = response_original(role="author", answered_finding_ids=["F2"])
    data["turns"][0].update(
        decision="revisions-requested",
        finding_ids=["F1"],
        artifact=outgoing,
        commit=REVISION,
        reviewer_response={"path": reviewer.name, "digest": reviewer.raw_digest},
    )
    if mode == "author-wrong-answer":
        data["turns"][0]["author_response"] = {
            "path": author.name,
            "digest": author.raw_digest,
        }
    data["turns"].append(
        {
            "turn": 2,
            "decision": "accepted",
            "finding_ids": [],
            "author_response": None,
            "reviewer_response": {"path": REVIEWER, "digest": DIGEST},
            "artifact": None,
            "commit": None,
        }
    )
    with pytest.raises(
        ReviewError, match="outgoing artifact conflicts|author dispositions conflict"
    ):
        native.map_native((manifest_original(data), reviewer, author))


def portable_turn(anchor, **overrides):
    source = SourceReference(REVIEWER, DIGEST)
    submitted = SubmittedTurn(1, "reviewer", "fixture", DIGEST, SUBMITTED, source)
    facts = native.NativeTurn(
        submitted, anchor, "provider", "model", START, BLOB, DIGEST, (), ()
    )
    header = {
        "schema": "aitm.review-response/v0",
        "level": "xpr",
        "story": 1,
        "role": "reviewer",
        "round": 1,
        "artifact_path": DOC,
        "artifact_digest": DIGEST,
        "reviewer_session": DIGEST,
        "agent": {
            "provider": "provider",
            "host": "fixture",
            "model_id": "model",
            "effort": "high",
        },
        "session_identity_kind": "native-fingerprint",
        "native_source": source.path,
        "native_source_digest": source.digest,
        "submitted_at": SUBMITTED,
        "started_at": anchor.started_at,
        "start_basis": anchor.basis,
    } | overrides
    return PortableResponse.model_validate(header), header, facts


@pytest.mark.parametrize(
    "mode", ["wrong-identity", "false-clock", "unknown-clock", "claim"]
)
def test_portable_timing_reports_only_a_proven_native_anchor(mode):
    anchor = TimingAnchor("unknown", None, None)
    extras = {}
    if mode == "wrong-identity":
        extras["native_source"] = AUTHOR
    elif mode == "false-clock":
        extras["started_at"] = PREVIOUS
    elif mode == "claim":
        anchor = TimingAnchor(
            "claim", PREVIOUS, SourceReference(MANIFEST, DIGEST), "test"
        )
        extras.update(start_source=f"{MANIFEST}#claim-test", start_source_digest=DIGEST)
    if mode in {"wrong-identity", "false-clock"}:
        with pytest.raises(
            ReviewError, match="native provenance|contradicts its native anchor"
        ):
            native._bind_turn(*portable_turn(anchor, **extras))
    else:
        assert native._bind_turn(*portable_turn(anchor, **extras)) is None


@pytest.mark.parametrize(
    "mode",
    [
        "missing-reference",
        "wrong-hash",
        "duplicate-reference",
        "revision-mismatch",
        "missing-turn",
        "blob-mismatch",
    ],
)
def test_bundle_requires_exact_native_originals_and_portable_revision_binding(
    monkeypatch, mode
):
    manifest = manifest_original(manifest_document())
    response, _, turn = portable_turn(TimingAnchor("unknown", None, None))
    author = response.model_copy(update={"role": "author"})
    reviewer_header = {} if mode == "missing-reference" else {"native_source": REVIEWER}
    author_header = {"native_source": REVIEWER} if mode == "duplicate-reference" else {}
    record = native.ReconstructedReview(
        manifest=SimpleNamespace(
            level="xpr",
            artifact_base_commit=START,
            final_digest=DIGEST,
            artifact_path=DOC,
        ),
        base_bytes=b"base",
        final_bytes=b"base",
        rounds=(
            SimpleNamespace(reviewer=response, author=author, input_bytes=b"base"),
        ),
        originals=(
            Original("review-manifest.md", b"portable"),
            Original("reviewer-response-1.md", b"reviewer"),
            Original("author-response-1.md", b"author"),
        ),
    )
    monkeypatch.setattr(
        native,
        "_parse",
        Mock(
            side_effect=[
                SimpleNamespace(header=reviewer_header),
                SimpleNamespace(header=author_header),
            ]
        ),
    )
    reader = Mock()
    read = Mock(
        side_effect=lambda _reader, path: {
            MANIFEST: manifest,
            REVIEWER: response_original(),
        }[path]
    )
    monkeypatch.setattr(native, "_read_nested", read)
    facts = native.PortableFacts(
        REVIEW,
        "XPR",
        SourceReference(MANIFEST, manifest.raw_digest),
        (native._Revision(path=DOC, blob=BLOB, digest=DIGEST, commit=START, turn=0),),
        () if mode == "missing-turn" else (turn,),
    )
    monkeypatch.setattr(native, "map_native", Mock(return_value=facts))
    monkeypatch.setattr(native, "_bind_turn", Mock())
    header = {
        "native_review_id": REVIEW,
        "native_revision_commit": REVISION if mode == "revision-mismatch" else START,
        "native_finalization_commit": REVISION,
        "native_manifest_digest": DIGEST
        if mode == "wrong-hash"
        else manifest.raw_digest,
    }
    expected = {
        "missing-reference": "requires retained response references",
        "wrong-hash": "manifest hash mismatch",
        "duplicate-reference": "ambiguous native response reference",
        "revision-mismatch": "manifest disagrees",
        "missing-turn": "missing native turn lineage",
        "blob-mismatch": "Git blob disagrees",
    }
    with pytest.raises(ReviewError, match=expected[mode]):
        native._bind_bundle(reader, record, header)
    if mode == "missing-reference":
        read.assert_not_called()
    elif mode == "wrong-hash":
        read.assert_called_once_with(reader, MANIFEST)
