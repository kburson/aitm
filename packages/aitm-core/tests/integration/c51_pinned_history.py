"""Explicit pytest witnesses for the original C51 planning Git objects."""

import os
from collections import Counter
from pathlib import Path

import pytest

from aitm_core.reviews.native import map_native, validate_bundle
from aitm_core.reviews.policy import ReviewPolicy
from aitm_core.reviews.portable import Original, ReviewError, reconstruct_bundle
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
from aitm_core.store.objects import Repository
from tests.integration.test_review_import import (
    EPICS,
    _binding_facts,
    _check_occurrence,
    _pinned_review_inputs,
)
from tests.support.c26 import raw_digest

LEGACY_TIP = "f7ad4bf57ea712ca02961ed3157718cd7ac865bc"
LEGACY_TREE = "e3f84d44d9f45d27174a876ad23aed73476dc939"


@pytest.fixture(scope="module")
def pinned_reviews():
    path = os.environ.get("AITM_C51_LEGACY_REPOSITORY")
    if not path or not Path(path).is_dir():
        pytest.fail(
            "Set AITM_C51_LEGACY_REPOSITORY to an existing planning Git checkout "
            f"containing commit {LEGACY_TIP}.",
            pytrace=False,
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
