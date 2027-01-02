"""Verify an archive against the original shared planning activation."""

from hashlib import sha256

import rfc8785

from aitm_core.delivery.observe import ArchiveObservation
from aitm_core.events import core_reducers, fold
from aitm_core.ext.registry import RegistryStatus, load_extensions
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import story_event_path
from aitm_core.reviews.source import capsule_path, read_capsule
from aitm_core.rules.trips import current_attempt, expansion_child
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.verification.deliverable_validation import (
    decode_deliverable_validation_receipt,
    pin_deliverable_format,
)

VARIANT = "archive-authority:shared-planning-v1"


def matches_installation(view, review):
    """Stable scope for both live qualification and terminal replay."""
    install = view.authority.workspace.installation
    if install.code_remote is None:
        return False
    store = install.store
    issuer = install.issuer
    graduation = view.life.graduation
    target = view.life.delivery_target
    if (
        issuer.backlog == "local"
        or store.planning_remote is None
        or issuer.backlog_repository != install.code_repository
        or install.code_remote_ref != store.code_default_ref
        or target is None
        or target != graduation.delivery_target
        or target.repository != install.code_repository
        or target.ref != store.code_default_ref
        or target.ref == store.planning_ref
        or review.reviewed.scope != target.ref
        or graduation.kind != "spike"
        or graduation.source_kind != "draft"
        or graduation.parent is not None
        or graduation.issue != f"{issuer.numbering_namespace}#{view.story}"
        or view.life.relationships.parent is not None
        or expansion_child(view.state, review.attempt) is not None
        or view.binding.purpose != BindingPurpose.DELIVERABLE
        or view.binding.branch is not None
    ):
        return False
    return True


def eligible(view, review):
    install = view.authority.workspace.installation
    if (
        not matches_installation(view, review)
        or view.policy.routing != install.routing
        or view.policy.writes_fenced
    ):
        return False
    registry = load_extensions(view.policy, view.authority.ports.extension_declarations)
    selected = registry.extension_status(install.issuer.backlog)
    return (
        selected.status == RegistryStatus.ENABLED
        and selected.registration is not None
        and selected.registration.backlog_factory is not None
    )


def introduction(logs, prefix):
    """The root must lack the activation. Reject removals and split writes."""
    previous = b""
    found = None
    for index, raw in enumerate(logs):
        if raw is None and index == 0:
            continue
        if not raw or not raw.endswith(b"\n") or not raw.startswith(previous):
            raise ValueError("Planning event history is incomplete or rewritten.")
        if raw == prefix and found is None:
            if not index or previous.count(b"\n") >= prefix.count(b"\n") - 1:
                raise ValueError(
                    "Cannot establish a single activation and clock write."
                )
            found = index
        previous = raw
    if found is None:
        raise ValueError("Missing archive activation revision.")
    return found


def _pin(view, review):
    install = view.authority.workspace.installation
    shared = view.checked.views.shared
    tip = view.snapshot.revision
    if (
        shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip != tip
        or view.checked.views.planning.observed_commit != tip
        or view.repo.ref != install.store.planning_ref
    ):
        raise ValueError("Archive needs the verified shared planning tip.")
    rows = view.evidence.facts.get("core.review.activated", ())
    (activation,) = (r for r in rows if r.envelope.id == review.activation_event)
    deliveries = [
        row
        for row in view.evidence.facts.get("core.delivery.verified", ())
        if row.payload.attempt == review.attempt
    ]
    if (
        len(deliveries) > 1
        or deliveries
        and (
            deliveries[0].envelope.sequence <= activation.envelope.sequence
            or deliveries[0].envelope.policy_digest != review.policy_digest
        )
    ):
        raise ValueError("Delivery does not follow its unique approval.")
    seq = activation.envelope.sequence
    lines = view.raw.splitlines(keepends=True)
    if len(lines) <= seq:
        raise ValueError("Archive clock is missing.")
    clock = validate_envelope(lines[seq])
    if (
        clock.type != "core.attempt.clock.changed"
        or clock.operation_id != activation.envelope.operation_id
        or clock.data.get("cause_event_id") != review.activation_event
        or clock.data.get("to") != "review-stopped"
    ):
        raise ValueError("Archive activation and stopped clock disagree.")
    history = view.repo.linear_blob_history(
        install.store.root_commit, tip, story_event_path(view.story)
    )
    prefix = b"".join(lines[: seq + 1])
    index = introduction(history.values(), prefix)
    if next(reversed(history.values())) != view.raw:
        raise ValueError("Archive history differs from the current story.")
    snapshot = view.repo.read_tree(tuple(history)[index])
    state = fold(lines[: seq + 1], core_reducers())
    return snapshot, state, prefix, activation


def context_digest(install, story, graduation, activation):
    store = install.store
    issuer = install.issuer
    q = activation.payload.deliverable
    values = [
        store.store_uuid,
        store.root_commit,
        install.planning_repository,
        store.planning_ref,
        install.code_repository,
        store.code_default_ref,
        [issuer.backlog, issuer.backlog_repository, issuer.numbering_namespace],
        story,
        graduation.model_dump(mode="json", by_alias=True),
        q.attempt,
        q.generation,
        q.binding,
        activation.envelope.id,
        q.model_dump(mode="json", by_alias=True),
    ]
    return sha256(rfc8785.dumps(values)).hexdigest()


def _lineage(state, review, activation):
    life = state.domains["lifecycle"]
    evidence = state.domains["evidence"]
    attempt = current_attempt(state)
    active = activation.payload
    q = active.deliverable
    if q is None or attempt is None:
        raise ValueError("Missing archive qualification.")
    plan = life.accepted_documents["plan"]
    recorded = evidence.reviews[review.review_id]
    registration = life.deliverables[q.registration_id]
    validation = next(
        (
            row
            for row in reversed(evidence.facts.get("core.deliverable.validated", ()))
            if (row.payload.attempt, row.payload.generation, row.payload.deliverable_id)
            == (q.attempt, q.generation, q.registration_id)
        ),
        None,
    )
    guard = next(
        (
            row
            for row in evidence.facts.get("core.guard.evaluated", ())
            if row.envelope.id == active.deliverable_guard_event_id
        ),
        None,
    )
    if (
        state.story_id != review.story
        or (
            attempt.started.attempt,
            attempt.generation,
            attempt.binding,
            attempt.source,
        )
        != (q.attempt, q.generation, q.binding, q.research_snapshot)
        or (plan.canonical_digest, plan.plan_generation)
        != (q.plan_digest, attempt.plan_generation)
        or q.source.baseline
        != f"{q.research_snapshot.commit}:{q.research_snapshot.tree}"
        or evidence.effective_reviews.get(review.review_id) != active
        or guard is None
        or guard.payload.deliverable != q
        or guard.envelope.sequence >= activation.envelope.sequence
        or active.review_id != review.review_id
        or activation.envelope.policy_digest != q.policy_digest
        or (active.attempt, active.generation, active.policy_digest)
        != (q.attempt, q.generation, q.policy_digest)
        or (review.attempt, review.generation, review.policy_digest, review.reviewed)
        != (q.attempt, q.generation, q.policy_digest, q.source)
        or active.proof_refs != review.proof_refs
        or recorded.verdict != "pass"
        or recorded.deliverable != q
        or recorded.capsule_digest != review.capsule_digest
        or not registration.prototype_sha256
        or (
            registration.path,
            registration.raw_digest,
            registration.attempt,
            registration.source_snapshot,
        )
        != (q.source.path, q.source.digest, q.attempt, q.research_snapshot.commit)
        or evidence.deliverable_registration_events.get(q.registration_id)
        != (q.registration_event_id,)
        or validation is None
        or validation.envelope.id != q.validation_event_id
        or validation.payload.validation_receipt != q.validation_receipt
        or validation.payload.result != "pass"
        or validation.payload.check_policy != q.policy_digest
        or validation.payload.input_baseline != q.research_snapshot.commit
        or validation.payload.deliverable_digest != registration.canonical_digest
    ):
        raise ValueError("Archive review lineage changed.")
    return life.graduation, plan, recorded, registration


def observe(view, review):
    install = view.authority.workspace.installation
    pin, state, prefix, activation = _pin(view, review)
    lineage = _lineage(state, review, activation)
    graduation, plan, recorded, registration = lineage
    q = activation.payload.deliverable
    if (
        lineage != _lineage(view.state, review, activation)
        or state.domains["lifecycle"].relationships.parent is not None
        or expansion_child(state, q.attempt) is not None
        or state.domains["evidence"].deliverable_review_entry is None
        or state.domains["evidence"].deliverable_review_entry.envelope.id
        != activation.payload.deliverable_guard_event_id
        or current_attempt(state).clock_mode != "review-stopped"
    ):
        raise ValueError("Archive activation does not match the current story.")
    paths = (
        story_event_path(view.story),
        q.source.path,
        plan.path,
        q.validation_receipt.path,
        capsule_path(view.story, review.review_id),
    )
    original = None
    for tree, log in ((pin.tree, prefix), (view.snapshot.tree, view.raw)):
        if not all(view.repo.has_regular_blob(tree, p) for p in paths):
            raise ValueError("Expected regular planning evidence.")
        blobs = view.repo.read_blobs(tree, paths)
        events, content, authored, raw, capsule = (blobs[p] for p in paths)
        if events != log or None in blobs.values():
            raise ValueError("Archive evidence is incomplete.")
        pin_deliverable_format(
            view.story,
            plan,
            authored,
            expected_plan_digest=q.plan_digest,
            policy_digest=q.policy_digest,
        )
        receipt = decode_deliverable_validation_receipt(
            view.story, q.validation_receipt, raw
        )
        approved = read_capsule(capsule, recorded, story=view.story)
        if (
            approved.deliverable != q
            or approved.source_bytes != content
            or sha256(content).hexdigest() != q.source.digest
            or (
                receipt.attempt,
                receipt.generation,
                receipt.binding,
                receipt.research_snapshot,
                receipt.policy_digest,
                receipt.plan_digest,
                receipt.registration_event_id,
                receipt.deliverable_id,
                receipt.path,
                receipt.raw_digest,
                receipt.canonical_digest,
            )
            != (
                q.attempt,
                q.generation,
                q.binding,
                q.research_snapshot,
                q.policy_digest,
                q.plan_digest,
                q.registration_event_id,
                q.registration_id,
                q.source.path,
                q.source.digest,
                registration.canonical_digest,
            )
            or (original is not None and original != (content, authored, raw, capsule))
        ):
            raise ValueError("Retained evidence differs from the approved archive.")
        original = content, authored, raw, capsule
    digest = context_digest(install, view.story, graduation, activation)
    return ArchiveObservation(
        target=graduation.delivery_target,
        digest=q.source.digest,
        content=content,
        authority="registered-archive",
        proof_refs=(
            VARIANT,
            f"archive-commit:{pin.revision}",
            f"archive-tree:{pin.tree}",
            f"archive-blob-sha256:{q.source.digest}",
            f"archive-context-sha256:{digest}",
        ),
    )


def check_replay(repo, shared, operation):
    """Check modes and log continuity before replaying byte preconditions."""
    from aitm_core.delivery.proofs import VerifiedDeliveryProof

    payload = operation.intent.payload
    if VARIANT.encode() not in payload:
        return
    proof = VerifiedDeliveryProof.model_validate_json(payload)
    if proof.method != "archive" or proof.proof_refs[0] != VARIANT:
        return
    # A stacked operation's old local parent need not be on the shared branch.
    # The published activation must be on both histories.
    pin = proof.proof_refs[1].removeprefix("archive-commit:")
    path = story_event_path(proof.review.story)
    history = repo.linear_blob_history(pin, shared.revision, path)
    previous = b""
    for raw in history.values():
        if not raw or not raw.startswith(previous):
            raise ValueError("Archive history changed during publication.")
        previous = raw
    if any(
        item.digest is not None and not repo.has_regular_blob(shared.tree, item.path)
        for item in operation.change.read_set
    ):
        raise ValueError("Archive custody changed during publication.")
