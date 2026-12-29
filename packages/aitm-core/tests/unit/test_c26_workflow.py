"""Preserve exact-content review behavior with seeded Git adapter responses."""

from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core.cli import review_import, review_turns
from aitm_core.store.bundle_filesystem import BUNDLE_FILESYSTEM
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from tests.support.c26 import (
    DESIGN,
    DESIGN_BYTES,
    PLAN,
    PLAN_A,
    PLAN_B,
    document,
    raw_digest,
    state,
)
from tests.support.c26 import document_review as document_review


def test_identity_map_routes_keep_the_exact_selected_bytes(tmp_path, monkeypatch):
    source = tmp_path / "identities.json"
    raw = b' { "evidence": "evidence:fixture", "bindings": [] }\n\n'
    reader = Mock(return_value=raw)
    monkeypatch.setattr(STATE_FILESYSTEM, "read", reader)
    staging = Mock(side_effect=AssertionError("identity map must not be copied"))
    monkeypatch.setattr(review_import, "TemporaryDirectory", staging)

    policy, evidence = review_import._review_policy(
        SimpleNamespace(identity_map=source, legacy_session_namespace="fixture")
    )
    assert policy.identities == review_turns._mapping(source)
    assert policy.legacy_session_namespace == "fixture"
    assert evidence == raw
    assert reader.call_args_list == [call(source), call(source)]
    staging.assert_not_called()

    reader.return_value = b"{}"
    with pytest.raises(ValueError, match="invalid review identity mapping"):
        review_turns._mapping(source)


def test_retained_capsule_stages_only_validated_bundle_files(monkeypatch):
    capsule = ".aitm/stories/000/16/evidence/reviews/selected"
    relative = ("base.md", "nested/artifact.bin", "timing/proof.json")
    paths = tuple(f"{capsule}/{path}" for path in relative)
    raw = b"exact\xff\x00bytes"
    snapshot = SimpleNamespace(tree="a" * 40)
    names = Mock(return_value=paths)
    read = Mock(return_value=dict(zip(paths, (None, raw, None), strict=True)))
    context = SimpleNamespace(snapshot=snapshot, backend=SimpleNamespace(read=read))
    workspace = SimpleNamespace(
        repo=SimpleNamespace(
            tree_path_names_under=names,
            _git=Mock(
                side_effect=AssertionError("capsule listing bypassed the adapter")
            ),
        )
    )
    roots = []

    def write(root, path, content):
        assert path == relative[1] and content == raw
        roots.append(root)
        target = root / path
        target.parent.mkdir()
        target.write_bytes(content)

    def reconstruct(root):
        assert roots == [root]
        assert not (root / relative[0]).exists()
        assert not (root / "timing").exists()
        assert (root / relative[1]).read_bytes() == raw
        return SimpleNamespace(manifest=SimpleNamespace(outcome="round-cap"))

    monkeypatch.setattr(
        BUNDLE_FILESYSTEM, "write_retained_review_file", write, raising=False
    )
    monkeypatch.setattr(review_import, "reconstruct_bundle", reconstruct)

    assert review_import._retained_review(
        workspace, context, 16, PLAN, "selected", None
    ) == (None, paths)
    names.assert_called_once_with(snapshot.tree, capsule)
    read.assert_called_once_with(snapshot, paths)
    (root,) = roots
    assert not root.exists()


def accept_own_design(boundary):
    cli, repo, options = boundary.cli, boundary.repo, boundary.options
    mapping = boundary.mapping
    source = boundary.bundle("design-review", DESIGN, "xpr", DESIGN_BYTES, DESIGN_BYTES)
    imported_design = cli(
        "review",
        "import",
        str(source),
        *options,
        "--doc",
        DESIGN,
        "--expected-base",
        raw_digest(DESIGN_BYTES),
        "--identity-map",
        str(mapping),
    )
    assert imported_design["local"] == "completed", imported_design
    story = state(repo)
    design_review = next(
        key
        for key, record in story.domains["evidence"].document_reviews.items()
        if record.path == DESIGN
    )
    accepted_design = cli(
        "design",
        "accept",
        *options,
        "--doc",
        DESIGN,
        "--review",
        design_review,
        "--identity-map",
        str(mapping),
    )
    assert accepted_design["local"] == "completed", accepted_design
    return design_review


def test_plan_review_import_replays_and_accepts_exact_content(document_review):
    boundary = document_review(PLAN_A)
    cli, repo, options = boundary.cli, boundary.repo, boundary.options
    anchor, mapping, tmp_path = boundary.anchor, boundary.mapping, boundary.scratch
    plan_a, plan_b = PLAN_A, PLAN_B
    opened = cli(
        "review",
        "open",
        "--anchor",
        str(anchor),
        "--story",
        "16",
        "--doc",
        PLAN,
        "--level",
        "sar",
    )
    assert opened["local"] == "completed", opened
    (plan_review,) = state(repo).domains["evidence"].document_reviews
    source = boundary.bundle("plan-review", PLAN, "sar", plan_a, plan_b)
    provisional = cli(
        "review",
        "turn",
        "--anchor",
        str(anchor),
        "--record",
        plan_review,
        "--response",
        str(source / "reviewer-response-1.md"),
    )
    assert provisional["local"] == "completed", provisional
    initial = (
        state(repo)
        .domains["evidence"]
        .document_reviews[plan_review]
        .turns[(1, "reviewer")]
    )

    old = repo.tip().revision
    workspace = boundary.workspace
    original_binding = boundary.binding
    import_options = (
        "review",
        "import",
        str(source),
        *options,
        "--doc",
        PLAN,
        "--expected-base",
        raw_digest(plan_a),
        "--identity-map",
        str(mapping),
        "--record",
        plan_review,
    )
    imported = cli(*import_options)
    assert imported["local"] == "completed" and imported["publication"] == "verified", (
        imported
    )
    new = repo.tip().revision
    assert repo.parent(repo.tip()) == old
    assert repo.shared == repo.tip()
    assert repo.lease_attempts[-1] == (new, old)
    assert repo.read_blobs(repo.tip().tree, (PLAN,))[PLAN] == plan_b
    assert (repo.root / PLAN).read_bytes() == plan_b
    story = state(repo)
    record = story.domains["evidence"].document_reviews[plan_review]
    assert len(record.turns) == 4 and record.turns[(1, "reviewer")] == initial
    assert not story.domains["lifecycle"].accepted_documents
    assert record.completion is not None

    # Restore the local state left by an interruption between the atomic
    # planning publication and workspace projection. The shared tip stays at B.
    (repo.root / PLAN).write_bytes(plan_a)
    with workspace.lock():
        workspace.persist(original_binding)
    projection = cli(*import_options)
    assert projection["local"] == "completed", projection
    assert projection["publication"] == "verified", projection
    assert (repo.root / PLAN).read_bytes() == plan_b
    assert repo.tip().revision == repo.shared.revision == new

    changed = source / "reviewer-response-2.md"
    preserved = changed.read_bytes()
    changed.write_bytes(preserved + b"\nA different retained original.\n")
    changed_options = tuple(
        raw_digest(plan_b) if arg == raw_digest(plan_a) else arg
        for arg in import_options
    )
    refused = cli(*changed_options)
    assert refused["local"] == "conflict", refused
    assert repo.tip().revision == new
    changed.write_bytes(preserved)

    accept_own_design(boundary)
    new = repo.tip().revision
    accepted = cli(
        "plan",
        "accept",
        *options,
        "--doc",
        PLAN,
        "--review",
        plan_review,
        "--identity-map",
        str(mapping),
    )
    assert accepted["local"] == "completed", accepted
    first = state(repo).domains["lifecycle"].accepted_documents["plan"]
    mapping_path = f".aitm/stories/000/16/evidence/review-identities/{raw_digest(mapping.read_bytes())}.json"
    assert first.plan_generation == 1
    assert first.source_planning_sha == new
    assert first.policy_digest == boundary.policy_digest
    assert first.raw_digest == raw_digest(plan_b)
    assert first.review_refs == (record.completion.manifest_path, mapping_path)
    assert first.levels == ("sar",)

    tip = repo.tip().revision
    stale = cli(
        "review",
        "import",
        str(tmp_path / "plan-review"),
        *options,
        "--doc",
        PLAN,
        "--expected-base",
        raw_digest(plan_a),
        "--identity-map",
        str(mapping),
        "--record",
        plan_review,
    )
    assert stale["local"] == "conflict", stale
    assert repo.tip().revision == tip

    # Simulate generated metadata regeneration on the planning ref. The
    # ordinary authored sync intentionally does not own generated fields.
    metadata = plan_b.replace(
        b'"title": "Review"', b'"title": "Review", "updated": "2026-11-28T00:00:00Z"'
    )
    generated = repo.advance_shared(PLAN, metadata)
    (repo.root / PLAN).write_bytes(metadata)
    original_acceptance = state(repo).domains["lifecycle"].accepted_documents["plan"]
    repeated = cli(
        "plan",
        "accept",
        *options,
        "--doc",
        PLAN,
        "--review",
        plan_review,
        "--identity-map",
        str(mapping),
    )
    assert repeated["local"] == "completed", repeated["evidence"]
    assert repo.tip().revision == repo.shared.revision == generated
    assert (
        state(repo).domains["lifecycle"].accepted_documents["plan"]
        == original_acceptance
    )


def test_round_cap_retains_evidence_without_changing_or_accepting_plan(document_review):
    boundary = document_review(PLAN_B)
    cli, repo, options = boundary.cli, boundary.repo, boundary.options
    mapping = boundary.mapping
    capped = boundary.bundle(
        "capped-review", PLAN, "sar", PLAN_B, document("plan", "Unaccepted cap output")
    )
    manifest = capped / "review-manifest.md"
    manifest.write_bytes(
        manifest.read_bytes().replace(b"outcome: exhausted", b"outcome: round-cap")
    )
    response = capped / "reviewer-response-2.md"
    response.write_bytes(
        response.read_bytes().replace(b"accepted", b"revisions-requested")
    )
    retained_cap = cli(
        "review",
        "import",
        str(capped),
        *options,
        "--doc",
        PLAN,
        "--expected-base",
        raw_digest(PLAN_B),
    )
    assert retained_cap["local"] == "completed", retained_cap
    caps = [
        key
        for key, record in state(repo).domains["evidence"].document_reviews.items()
        if record.completion and record.completion.outcome == "round-cap"
    ]
    assert len(caps) == 1
    assert (repo.root / PLAN).read_bytes() == PLAN_B
    assert repo.read_blobs(repo.tip().tree, (PLAN,))[PLAN] == PLAN_B
    unaccepted = cli(
        "plan",
        "accept",
        *options,
        "--doc",
        PLAN,
        "--review",
        caps[0],
        "--identity-map",
        str(mapping),
    )
    assert unaccepted["local"] != "completed", unaccepted

    assert "plan" not in state(repo).domains["lifecycle"].accepted_documents


def test_own_design_acceptance_requires_current_assurance(document_review):
    boundary = document_review(PLAN_B)
    cli, repo, options = boundary.cli, boundary.repo, boundary.options
    mapping = boundary.mapping
    plan_bundle = boundary.bundle("prior-plan", PLAN, "sar", PLAN_B, PLAN_B)
    introduced = cli(
        "review",
        "import",
        str(plan_bundle),
        *options,
        "--doc",
        PLAN,
        "--expected-base",
        raw_digest(PLAN_B),
        "--identity-map",
        str(mapping),
    )
    assert introduced["local"] == "completed"
    (plan_review,) = state(repo).domains["evidence"].document_reviews
    plan_accepted = cli(
        "plan",
        "accept",
        *options,
        "--doc",
        PLAN,
        "--review",
        plan_review,
        "--identity-map",
        str(mapping),
    )
    assert plan_accepted["local"] == "refused"
    assert "plan" not in state(repo).domains["lifecycle"].accepted_documents
    design_review = accept_own_design(boundary)
    plan_accepted = cli(
        "plan",
        "accept",
        *options,
        "--doc",
        PLAN,
        "--review",
        plan_review,
        "--identity-map",
        str(mapping),
    )
    assert plan_accepted["local"] == "completed"
    accepted_plan = state(repo).domains["lifecycle"].accepted_documents["plan"]
    assert set(state(repo).domains["lifecycle"].accepted_documents) == {
        "plan",
        "design",
    }

    assert repo.read_blobs(repo.tip().tree, (DESIGN,))[DESIGN] == DESIGN_BYTES
    assert (repo.root / DESIGN).read_bytes() == DESIGN_BYTES
    assert state(repo).domains["lifecycle"].accepted_documents["plan"] == accepted_plan
    repo.advance_assurance()
    source = boundary.bundle(
        "historical-manual",
        DESIGN,
        "xpr",
        DESIGN_BYTES,
        document("design", "Historical output"),
    )
    historical = cli(
        "review",
        "import",
        str(source),
        *options,
        "--doc",
        DESIGN,
        "--expected-base",
        raw_digest(DESIGN_BYTES),
        "--identity-map",
        str(mapping),
    )
    assert historical["local"] == "completed", historical
    assert any(
        "without current acceptance eligibility" in e for e in historical["evidence"]
    )
    assert (repo.root / DESIGN).read_bytes() == DESIGN_BYTES
    assert repo.read_blobs(repo.tip().tree, (DESIGN,))[DESIGN] == DESIGN_BYTES
    historical_record = next(
        key
        for key, review in state(repo).domains["evidence"].document_reviews.items()
        if review.path == DESIGN and key != design_review
    )
    refused = cli(
        "design",
        "accept",
        *options,
        "--doc",
        DESIGN,
        "--review",
        historical_record,
        "--identity-map",
        str(mapping),
    )
    assert refused["local"] == "refused", refused
    assert state(repo).domains["lifecycle"].accepted_documents["plan"] == accepted_plan
