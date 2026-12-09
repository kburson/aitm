"""Qualify exact review replay and lossless migration of historical evidence."""

import json
import os
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path

import pytest

from aitm_core.documents import _parse
from aitm_core.migration.bindings import preserve_accepted_bindings
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0
from aitm_core.reviews.native import map_native, validate_bundle
from aitm_core.reviews.policy import ReviewPolicy
from aitm_core.reviews.portable import Original, ReviewError, reconstruct_bundle
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
from aitm_core.store.objects import Repository
from tests.integration.test_c46 import git
from tests.integration.test_c46 import legacy as legacy
from tests.support.c26 import PLAN, PLAN_A, PLAN_B, raw_digest, state
from tests.support.c26 import _review as write_portable_review
from tests.support.c26 import document_review as document_review
from tests.unit.test_c15 import EVENTS

LEGACY_TIP = "f7ad4bf57ea712ca02961ed3157718cd7ac865bc"
LEGACY_TREE = "e3f84d44d9f45d27174a876ad23aed73476dc939"
EPICS = (".aitm/stories/000/1/", ".aitm/stories/000/2/")
STARTED = "2026-11-09T04:00:00.000012Z"
SUBMITTED = "2026-11-09T04:01:00.000034Z"
VERIFIED = "2026-11-09T04:02:00.000056Z"


def _binding_facts(files):
    return [json.loads(raw) for path, raw in files.items() if "/bindings/" in path]


def _pinned_review_inputs(repository, tip):
    inventory = inventory_v0(tip, reader=repository)
    mapped = map_v0(inventory)
    entries = [entry for entry in inventory.files if entry.path.startswith(EPICS)]
    sources = repository.read_blobs(
        inventory.input_tree, tuple(entry.path for entry in entries)
    )
    for entry in entries:
        assert sources[entry.path] is not None
        if entry.raw_digest is not None:
            assert sha256(sources[entry.path]).hexdigest() == entry.raw_digest
    epic_events = tuple(row for row in mapped.events if row.story in (1, 2))
    bindings = preserve_accepted_bindings(
        mapped.model_copy(update={"events": epic_events}), sources
    )
    return inventory, sources, bindings


def _check_occurrence(fact, sources):
    origin = fact["origin"]
    line = sources[origin["path"]].splitlines(keepends=True)[origin["line"] - 1]
    assert sha256(line).hexdigest() == origin["raw_digest"]
    event = json.loads(line)
    assert fact["original_event"] == event
    assert fact["identity"] == event.get(
        "id", f"{origin['path']}:{origin['line']}:{origin['raw_digest']}"
    )
    assert fact["occurred_at"] == event["ts"]


def test_cutover_review_binding_replays_portable_bytes_from_pinned_git(legacy):
    checkout, _ = legacy
    document = f"{EPICS[0]}design/qualification.md"
    base = b'---\n{"schema":"aitm.doc/v0","story":1,"role":"design"}\n---\nBase.\n'
    final = base.replace(b"Base.", b"Reviewed.")
    latest = base.replace(b"Base.", b"Unreviewed latest draft.")
    (checkout / document).parent.mkdir()
    (checkout / document).write_bytes(latest)
    bundle = f"{EPICS[0]}design/reviews/fixture"
    (checkout / bundle).parent.mkdir()
    write_portable_review(checkout / bundle, document, "sar", base, final)
    manifest = f"{bundle}/review-manifest.md"
    manifest_file = checkout / manifest
    manifest_file.write_bytes(
        manifest_file.read_bytes()
        .replace(b"story: 16", b"story: 1")
        .replace(
            b"outcome: exhausted",
            f"outcome: exhausted\nverified_at: {VERIFIED}".encode(),
        )
    )
    for path in (checkout / bundle).glob("*-response-*.md"):
        lines = path.read_bytes().splitlines(keepends=True)
        path.write_bytes(
            b"".join(
                f"started_at: {STARTED}\nsubmitted_at: {SUBMITTED}\n".encode()
                if line.startswith(b"submitted_at:")
                else line
                for line in lines
            ).replace(b"story: 16", b"story: 1")
        )
    reviewer = f"{bundle}/reviewer-response-1.md"
    submitted = {
        "v": 0,
        "id": "fixture-sar-live-turn",
        "story": 1,
        "type": "core.doc-review.submitted",
        "ts": SUBMITTED,
        "data": {
            "doc": document,
            "level": "sar",
            "role": "reviewer",
            "round": 1,
            "response": reviewer,
            "input_digest": f"sha256:{raw_digest(base)}",
            "start_basis": "recorded",
            "started_at": STARTED,
            "submitted_at": SUBMITTED,
        },
    }
    backfill = submitted | {
        "id": "fixture-sar-backfill-turn",
        "backfill": {"source": reviewer},
    }
    completed = {
        "v": 0,
        "id": "fixture-sar-completion",
        "story": 1,
        "type": "core.doc-review.completed",
        "ts": VERIFIED,
        "backfill": {"source": manifest},
        "data": {
            "doc": document,
            "level": "sar",
            "manifest": manifest,
            "rounds": 2,
            "outcome": "exhausted",
            "final_digest": f"sha256:{raw_digest(final)}",
            "ended_at": VERIFIED,
        },
    }
    incomplete = {
        "v": 0,
        "id": "fixture-missing-xpr-proof",
        "story": 1,
        "type": "core.doc.accepted",
        "ts": VERIFIED,
        "data": {
            "path": document,
            "raw_digest": raw_digest(b"Unretained XPR candidate"),
            "level": "xpr",
            "manifest": f"{EPICS[0]}design/reviews/missing/review-manifest.md",
        },
    }
    with (checkout / f"{EPICS[0]}events.jsonl").open("ab") as stream:
        for row in (submitted, backfill, completed, incomplete):
            stream.write(json.dumps(row).encode() + b"\n")
    git(checkout, "add", ".aitm")
    git(
        checkout,
        "-c",
        "user.name=C51 fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-m",
        "Legacy document review evidence",
    )
    tip = git(checkout, "rev-parse", "HEAD")
    repository = Repository(checkout, "refs/heads/planning")
    _, sources, bindings = _pinned_review_inputs(repository, tip)
    facts = {fact["identity"]: fact for fact in _binding_facts(bindings)}
    for original in (submitted, backfill, completed, incomplete):
        _check_occurrence(facts[original["id"]], sources)

    record = reconstruct_bundle(checkout / bundle)
    assert record.base_bytes == base
    assert record.final_bytes == final
    assert [(item.input_bytes, item.output_bytes) for item in record.rounds] == [
        (base, final),
        (final, final),
    ]
    assert sources[document] == latest
    fact = facts[completed["id"]]
    assert fact["acceptance"] == "historical-only"
    assert fact["source_raw_digest"] == raw_digest(latest)
    assert bindings[fact["snapshot_path"]] == final
    assert fact["completion_backfill"]["source_verified_at"] == VERIFIED
    assert fact["completion_backfill"]["source_raw_digest"] == raw_digest(
        sources[manifest]
    )
    assert fact["completion_backfill"]["status"] == "reconciled"
    [proof] = fact["proofs"]
    assert proof["coverage"] == "portable-turns-verified"
    assert proof["originals"] == {
        f"{bundle}/{item.name}": raw_digest(item.raw) for item in record.originals
    }
    for original in (submitted, backfill):
        turn = facts[original["id"]]["turn"]
        assert turn["status"] == "reconciled"
        assert turn["response_raw_digest"] == raw_digest(sources[reviewer])
        assert (turn["source_started_at"], turn["source_submitted_at"]) == (
            STARTED,
            SUBMITTED,
        )
    assert facts[submitted["id"]]["turn"]["backfill_source_path"] is None
    assert facts[backfill["id"]]["turn"]["backfill_source_path"] == reviewer
    missing = facts[incomplete["id"]]
    assert missing["acceptance"] == "unresolved" and missing["snapshot_path"] is None
    [unproved] = missing["proofs"]
    assert (unproved["level"], unproved["status"], unproved["source_raw_digest"]) == (
        "xpr",
        "unresolved",
        None,
    )


def _import_options(boundary, source, *, record=None):
    return (
        "review",
        "import",
        str(source),
        *boundary.options,
        "--doc",
        PLAN,
        "--expected-base",
        raw_digest(PLAN_A),
        "--identity-map",
        str(boundary.mapping),
        *(("--record", record) if record else ()),
    )


def test_review_import_normalizes_live_and_backfill_once(document_review):
    boundary = document_review(PLAN_A)
    cli, repo = boundary.cli, boundary.repo
    opened = cli(
        "review",
        "open",
        "--anchor",
        str(boundary.anchor),
        "--story",
        "16",
        "--doc",
        PLAN,
        "--level",
        "sar",
    )
    assert opened["local"] == "completed", opened
    (record_id,) = state(repo).domains["evidence"].document_reviews
    source = boundary.bundle("qualification", PLAN, "sar", PLAN_A, PLAN_B)
    response = source / "reviewer-response-1.md"
    live = cli(
        "review",
        "turn",
        "--anchor",
        str(boundary.anchor),
        "--record",
        record_id,
        "--response",
        str(response),
    )
    assert live["local"] == "completed", live
    before = state(repo).domains["evidence"].document_reviews[record_id]
    options = _import_options(boundary, source, record=record_id)
    imported = cli(*options)
    assert imported["local"] == "completed", imported["evidence"]
    assert imported["publication"] == "verified", imported
    snapshot = repo.tip()
    evidence = state(repo).domains["evidence"]
    assert tuple(evidence.document_reviews) == (record_id,)
    review = evidence.document_reviews[record_id]
    assert review.opening == before.opening
    assert review.turns[(1, "reviewer")] == before.turns[(1, "reviewer")]
    assert review.completion.outcome == "exhausted"
    keys = {(1, "reviewer"), (1, "author"), (2, "reviewer"), (2, "author")}
    assert set(review.turns) == keys
    event_log = repo.read_blobs(snapshot.tree, (EVENTS,))[EVENTS]
    published_turns = [
        row["data"]
        for line in event_log.splitlines()
        if (row := json.loads(line))["type"] == "core.doc-review.submitted"
    ]
    assert Counter(
        (row["round"], row["role"]) for row in published_turns
    ) == dict.fromkeys(keys, 1)
    for (index, role), turn in review.turns.items():
        original = (source / f"{role}-response-{index}.md").read_bytes()
        assert turn.source_digest == raw_digest(original)
        assert (
            repo.read_blobs(snapshot.tree, (turn.response_path,))[turn.response_path]
            == original
        )
    assert repo.read_blobs(snapshot.tree, (PLAN,))[PLAN] == PLAN_B
    assert state(repo).domains["lifecycle"].accepted_documents == {}


@pytest.mark.parametrize("mode", ("incomplete", "blocked", "unsubmitted"))
def test_review_import_does_not_promote_unqualified_attempt(document_review, mode):
    boundary = document_review(PLAN_A)
    source = boundary.bundle("unqualified", PLAN, "sar", PLAN_A, PLAN_B)
    if mode == "incomplete":
        (source / "author-response-2.md").unlink()
    elif mode == "blocked":
        path = source / "review-manifest.md"
        path.write_bytes(
            path.read_bytes().replace(
                b"outcome: exhausted", b"outcome: exhausted\nnative_status: blocked"
            )
        )
    else:
        path = source / "reviewer-response-2.md"
        path.write_bytes(
            b"".join(
                line
                for line in path.read_bytes().splitlines(keepends=True)
                if not line.startswith(b"submitted_at:")
            )
        )
    before = boundary.repo.tip()
    before_story = state(boundary.repo)
    result = boundary.cli(*_import_options(boundary, source))
    assert result["local"] in {"refused", "integrity-error"}, result
    assert boundary.repo.tip() == boundary.repo.shared == before
    after = state(boundary.repo)
    assert after == before_story
    assert after.domains["lifecycle"].accepted_documents == {}
    assert (boundary.repo.root / PLAN).read_bytes() == PLAN_A


@pytest.fixture(scope="module")
def pinned_reviews():
    path = os.environ.get("AITM_C51_LEGACY_REPOSITORY")
    if path is None:
        pytest.skip(
            "set AITM_C51_LEGACY_REPOSITORY to read the pinned planning objects"
        )
    repository = Repository(Path(path), "refs/heads/planning")
    inventory, sources, bindings = _pinned_review_inputs(repository, LEGACY_TIP)
    assert inventory.input_tree == LEGACY_TREE
    return repository, sources, bindings


def _native_policy(native):
    participants = dict.fromkeys(
        Participant("native-fingerprint", turn.response.fingerprint, turn.provider)
        for turn in native.turns
    )
    return ReviewPolicy(
        ("native-consensus-authority-unavailable",),
        IdentityMapping(
            "pinned public native fingerprints",
            tuple(
                IdentityBinding(participant, participant.session, participant.provider)
                for participant in participants
            ),
        ),
    )


def test_pinned_history_replays_original_portable_and_native_versions(
    pinned_reviews, tmp_path
):
    repository, sources, bindings = pinned_reviews
    portable_levels = Counter()
    native_turns = {1: [], 2: []}
    bound_proofs = {
        proof["source_path"]: proof
        for fact in _binding_facts(bindings)
        for proof in fact["proofs"]
        if proof["status"] == "verified-snapshot"
    }
    for manifest in sorted(
        path for path in sources if path.endswith("/review-manifest.md")
    ):
        prefix = manifest.removesuffix("review-manifest.md")
        files = {
            path.removeprefix(prefix): raw
            for path, raw in sources.items()
            if path.startswith(prefix)
        }
        workspace = tmp_path / str(sum(portable_levels.values()))
        for name, raw in files.items():
            target = workspace / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        review = reconstruct_bundle(workspace)
        story, level = review.manifest.story, review.manifest.level
        assert prefix.startswith(EPICS[story - 1])
        portable_levels[story, level] += 1
        assert all(
            original.raw == files[original.name] for original in review.originals
        )
        if manifest in bound_proofs:
            proof = bound_proofs.pop(manifest)
            assert proof["originals"] == {
                f"{prefix}{original.name}": raw_digest(original.raw)
                for original in review.originals
            }
            assert review.final_bytes == bindings[proof["snapshot_path"]]

        native_originals = tuple(
            Original(name, raw)
            for name, raw in files.items()
            if name.startswith("native/")
            and (name.endswith("-review-manifest.md") or "-response-" in name)
        )
        if not native_originals:
            continue
        native = map_native(native_originals)
        native_turns[story].append(len(native.turns))
        assert native.classification.lower() == level == "xpr"
        for revision, round_ in zip(native.revisions, review.rounds, strict=True):
            tree = repository.commit_tree_oid(revision.commit)
            assert (
                repository.read_blobs(tree, (revision.path,))[revision.path]
                == round_.input_bytes
            )
            assert revision.digest == f"sha256:{raw_digest(round_.input_bytes)}"
        assert native.revisions[-1].digest == f"sha256:{raw_digest(review.final_bytes)}"
        for turn in native.turns:
            round_ = review.rounds[turn.response.round - 1]
            response = (
                round_.reviewer if turn.response.role == "reviewer" else round_.author
            )
            assert turn.response.submitted_at == response.submitted_at
            assert (
                turn.source_digest
                == f"sha256:{raw_digest(files[turn.response.source.path])}"
            )

        policy = _native_policy(native)
        if story == 1:
            # The archived synthetic final author response repeats a native source.
            # Its byte replay and native originals remain valid historical evidence.
            with pytest.raises(
                ReviewError, match="ambiguous native response reference"
            ):
                validate_bundle(workspace, policy)
            first, second, third = native.turns
            assert [
                (item.anchor.basis, item.anchor.started_at) for item in native.turns
            ] == [
                ("claim", "2026-11-09T03:53:44.290Z"),
                ("claim", "2026-11-09T03:57:41.019Z"),
                ("prior-submit", "2026-11-09T04:00:16.775Z"),
            ]
            assert first.anchor.source == second.anchor.source == native.manifest
            assert third.anchor.source == second.response.source
        else:
            validated = validate_bundle(workspace, policy)
            assert validated.native is not None
            assert validated.native.turns == native.turns
            assert validated.record.final_bytes == review.final_bytes
    assert not bound_proofs
    assert portable_levels == {
        (1, "sar"): 2,
        (1, "spr"): 1,
        (1, "xpr"): 1,
        (2, "sar"): 2,
        (2, "spr"): 2,
        (2, "xpr"): 4,
    }
    assert {story: sorted(counts) for story, counts in native_turns.items()} == {
        1: [3],
        2: [5, 5, 5, 9],
    }


def test_pinned_history_preserves_exact_review_occurrences_and_timing(pinned_reviews):
    _, sources, bindings = pinned_reviews
    facts = _binding_facts(bindings)
    assert Counter(fact["acceptance"] for fact in facts) == {
        "historical-only": 3,
        "unresolved": 10,
    }
    assert {fact["story"] for fact in facts} == {1}
    for fact in facts:
        _check_occurrence(fact, sources)
    turns = [fact for fact in facts if "turn" in fact]
    assert Counter(fact["turn"]["status"] for fact in turns) == {
        "reconciled": 8,
        "unresolved": 2,
    }
    for fact in turns:
        turn = fact["turn"]
        source = turn["response_path"]
        assert turn["response_raw_digest"] == raw_digest(sources[source])
        assert turn["backfill_source_path"] == source
        assert turn["backfill_source_raw_digest"] == turn["response_raw_digest"]
        assert turn["source_submitted_at"] == fact["occurred_at"]
        if turn["start_source_path"]:
            assert turn["start_source_raw_digest"] == raw_digest(
                sources[turn["start_source_path"]]
            )
        if turn["start_basis"] == "claim":
            assert turn["status"] == "unresolved"
            assert turn["unresolved"] == ["start-basis-unavailable"]
    assert [
        fact["turn"]["source_started_at"]
        for fact in turns
        if fact["turn"]["status"] == "unresolved"
    ] == ["2026-11-09T03:53:44.261Z", "2026-11-09T03:52:36.704Z"]

    completions = {}
    for fact in facts:
        if "completion_backfill" not in fact:
            continue
        backfill = fact["completion_backfill"]
        assert backfill["status"] == "reconciled"
        assert backfill["source_verified_at"] == fact["occurred_at"]
        [proof] = fact["proofs"]
        assert backfill["source_path"] == proof["source_path"]
        assert (
            backfill["source_raw_digest"]
            == proof["source_raw_digest"]
            == raw_digest(sources[proof["source_path"]])
        )
        assert proof["status"] == "verified-snapshot"
        raw = bindings[fact["snapshot_path"]]
        assert (
            raw_digest(raw)
            == proof["snapshot_raw_digest"]
            == fact["declared_raw_digest"]
        )
        completions[proof["level"]] = (fact["occurred_at"], raw_digest(raw))
    assert completions == {
        "sar": (
            "2026-11-09T02:57:04Z",
            "faa18da7dfaf52fd9180dcfa241f23020fb02f9bdfce4c5f678a97d4cfc3e6ba",
        ),
        "spr": (
            "2026-11-09T03:03:04Z",
            "faa18da7dfaf52fd9180dcfa241f23020fb02f9bdfce4c5f678a97d4cfc3e6ba",
        ),
        "xpr": (
            "2026-11-09T04:07:07Z",
            "cf16a5b22f6eaf643885f6694f35d82181a684c36e1b4f2595fb4c8016138b93",
        ),
    }


def _frontmatter(data, body=b""):
    return b"---\n" + json.dumps(data).encode() + b"\n---\n" + body


def test_hosted_native_review_binds_exact_originals_and_rejects_blocked_or_unsubmitted(
    tmp_path,
):
    folder = tmp_path / "bundle"
    write_portable_review(folder, PLAN, "xpr", PLAN_A, PLAN_A)
    native_id = "review-c51-fixture"
    start_commit = "a" * 40
    finalization = "b" * 40
    fingerprint = "sha256:" + "c" * 64
    other = "sha256:" + "d" * 64
    raw_artifact = f"sha256:{raw_digest(PLAN_A)}"
    artifact_blob = sha1(
        f"blob {len(PLAN_A)}\0".encode() + PLAN_A, usedforsecurity=False
    ).hexdigest()
    source = f"native/{native_id}-reviewer-response-1.md"
    native_manifest = f"native/{native_id}-review-manifest.md"
    (folder / "native").mkdir()

    reviewer = {
        "schema": "ai-peer-review.response/v1",
        "review_id": native_id,
        "role": "reviewer",
        "turn": 1,
        "commit_mode": "normal",
        "authority_assurance": "unavailable",
        "artifact_path": PLAN,
        "artifact_commit": start_commit,
        "artifact_blob": artifact_blob,
        "artifact_digest": raw_artifact,
        "agent": {
            "host": "fixture",
            "provider": "other",
            "model_id": "fixture",
            "session_fingerprint": fingerprint,
        },
        "submitted_at": SUBMITTED,
    }
    decision = b"## Decision\n\naccepted\n"
    reviewer_bytes = _frontmatter(reviewer, decision)
    manifest = {
        "schema": "ai-peer-review.manifest/v1",
        "review_id": native_id,
        "status": "accepted",
        "commit_mode": "normal",
        "acceptance_basis": "reviewer-consensus",
        "authority_assurance": "unavailable",
        "artifact_path": PLAN,
        "startup_commit": start_commit,
        "final_commit": start_commit,
        "runtime": {"classification": "XPR"},
        "artifact_history": [
            {
                "commit": start_commit,
                "path": PLAN,
                "blob": artifact_blob,
                "digest": raw_artifact,
                "turn": 0,
            }
        ],
        "turns": [
            {
                "turn": 1,
                "decision": "accepted",
                "finding_ids": [],
                "reviewer_response": {
                    "path": source,
                    "digest": f"sha256:{raw_digest(reviewer_bytes)}",
                },
                "author_response": None,
                "artifact": None,
                "commit": None,
            }
        ],
        "claims": [
            {
                "claim_id": "fixture",
                "role": "reviewer",
                "host": "fixture",
                "session_fingerprint": fingerprint,
                "claimed_at": STARTED,
            }
        ],
    }
    (folder / source).write_bytes(reviewer_bytes)
    manifest_bytes = b"```json\n" + json.dumps(manifest).encode() + b"\n```\n"
    (folder / native_manifest).write_bytes(manifest_bytes)

    def annotate(name, **claims):
        path = folder / name
        original = _parse(path.read_bytes())
        path.write_bytes(_frontmatter(original.header | claims, original.body))

    annotate(
        "review-manifest.md",
        artifact_base_commit=start_commit,
        native_status="accepted",
        native_review_id=native_id,
        native_revision_commit=start_commit,
        native_finalization_commit=finalization,
        authority_assurance="unavailable",
        commit_mode="normal",
    )
    annotate(
        "reviewer-response-1.md",
        artifact_base_commit=start_commit,
        reviewer_session=fingerprint,
        session_identity_kind="native-fingerprint",
        submitted_at=SUBMITTED,
        started_at=STARTED,
        start_basis="claim",
        start_source=f"{native_manifest}#claim-fixture",
        native_source=source,
        native_source_digest=f"sha256:{raw_digest(reviewer_bytes)}",
    )
    annotate(
        "author-response-1.md",
        artifact_base_commit=start_commit,
        author_session=other,
        session_identity_kind="native-fingerprint",
        submitted_at=VERIFIED,
    )
    policy = ReviewPolicy(
        ("native-consensus-authority-unavailable",),
        IdentityMapping(
            "fixture session registry",
            (
                IdentityBinding(
                    Participant("native-fingerprint", fingerprint, "other"),
                    "reviewer",
                    "other",
                ),
                IdentityBinding(
                    Participant("native-fingerprint", other, "fixture"),
                    "author",
                    "fixture",
                ),
            ),
        ),
    )
    validated = validate_bundle(folder, policy)
    assert validated.record.final_bytes == PLAN_A
    assert validated.native is not None
    assert validated.native.finalization_commit == finalization
    (turn,) = validated.native.turns
    assert turn.response.submitted_at == SUBMITTED
    assert turn.anchor.started_at == STARTED
    originals = {original.name: original.raw for original in validated.record.originals}
    assert originals[native_manifest] == manifest_bytes
    assert originals[source] == reviewer_bytes

    blocked = (
        b"```json\n"
        + json.dumps(manifest | {"status": "blocked"}).encode()
        + b"\n```\n"
    )
    with pytest.raises(ReviewError, match="invalid or unaccepted native manifest"):
        map_native(
            (Original(native_manifest, blocked), Original(source, reviewer_bytes))
        )
    del reviewer["submitted_at"]
    unsubmitted = _frontmatter(reviewer, decision)
    manifest["turns"][0]["reviewer_response"]["digest"] = (
        f"sha256:{raw_digest(unsubmitted)}"
    )
    pending = b"```json\n" + json.dumps(manifest).encode() + b"\n```\n"
    with pytest.raises(ReviewError, match="invalid or unsubmitted native response"):
        map_native((Original(native_manifest, pending), Original(source, unsubmitted)))
