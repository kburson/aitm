"""Qualify managed verification for the one exact evidence recovery holder."""

from hashlib import sha256

import rfc8785

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import EvidenceSessionStarted
from aitm_core.models.operations import story_event_path
from aitm_core.models.verification import RecoveryCapture
from aitm_core.rules.trips import current_attempt
from aitm_core.store.workspace import BindingConflict, Workspace

RECOVERY_EFFECT = "core.verification.recovery-effective"


def _story(installation, snapshot, binding):
    repo = installation.repository
    path = story_event_path(binding.scope.story)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw or not repo.has_regular_blob(snapshot.tree, path):
        raise BindingConflict("The exact recovery story is unavailable.")
    return raw, fold(raw.splitlines(keepends=True), core_reducers())


def _plan(installation, snapshot, raw, state):
    from aitm_core.recovery_terminal import _plan_pin

    life = state.domains["lifecycle"]
    active = current_attempt(state)
    return _plan_pin(installation.repository, snapshot.tree, life, active, raw)


def require_recovery_holder(
    installation, checked, snapshot, binding, *, capability="managed-verification"
):
    """Require authoritative custody and the still-selected original Plan."""
    from aitm_core.recovery import RecoveryHold
    from aitm_core.recovery_binding import read_evidence_holder

    raw, state = _story(installation, snapshot, binding)
    if checked.policy is None or checked.policy.config.test.selection is not None:
        raise BindingConflict(
            "Recovery requires the configured baseline verification command."
        )
    holder = read_evidence_holder(
        installation,
        checked=checked,
        snapshot=snapshot,
        state=state,
        binding=binding,
        capability=capability,
    )
    if isinstance(holder, RecoveryHold):
        raise holder
    if (
        holder.mode != "rerun"
        or _plan(installation, snapshot, raw, state) != holder.work_pin.plan
    ):
        raise BindingConflict(
            "Recovery requires the exact rerun holder and accepted Plan."
        )
    return holder


def capture_pin(holder):
    return RecoveryCapture(
        authority=holder.authority.authority_id,
        holder_event=holder.holder_event,
        work_ref=holder.work_pin.implementation_ref,
        plan_digest=holder.work_pin.plan.raw_digest,
    )


def recovery_material(installation, binding, policy):
    """Read actual live Git material for capture rechecks, without refreshing."""
    repo = installation.repository
    snapshot = repo.tip()
    raw, state = _story(installation, snapshot, binding)
    active = current_attempt(state)
    authority = active.recovery if active else None
    origin = authority.origin if authority is not None else None
    if (
        origin is None
        or not active.recovery_bound
        or active.closed
        or active.clock_mode not in {"active", "review-stopped"}
        or (active.binding, active.generation) != (binding.identity, binding.generation)
        or (authority.authority_id, authority.source)
        != (binding.recovery_authority, binding.source)
        or binding.purpose != BindingPurpose.EVIDENCE
        or Workspace(installation).require(
            binding.scope, binding.identity, binding.generation, binding.session
        )
        != binding
        or repo.require_direct_ref(origin.work_ref) != origin.work.commit
        or repo.read_tree(origin.work.commit).tree != origin.work.tree
        or repo.require_direct_ref(installation.store.code_default_ref)
        != policy.revision
        or (policy.source.digest, policy.workflow.digest)
        != (origin.policy_digest, origin.workflow_digest)
        or policy.config.test.inputs
        or policy.config.test.selection is not None
    ):
        raise BindingConflict("The exact recovery source or holder changed.")
    plan = _plan(installation, snapshot, raw, state)
    if plan is None or plan.raw_digest != origin.plan_digest:
        raise BindingConflict("The exact recovery Plan changed.")
    matched = [
        row
        for line in raw.splitlines(keepends=True)
        if (row := validate_envelope(line)).type == "core.session.started"
        and row.operation_id == binding.identity
    ]
    if len(matched) != 1:
        raise BindingConflict("The recovery holder event is unavailable.")
    (row,) = matched
    from json import dumps

    holder = EvidenceSessionStarted.model_validate_json(dumps(row.data))
    if holder.consumption is None or holder.consumption.mode != "rerun":
        raise BindingConflict("The recovery holder lacks rerun mode.")
    return origin.work, RecoveryCapture(
        authority=authority.authority_id,
        holder_event=row.id,
        work_ref=origin.work_ref,
        plan_digest=origin.plan_digest,
    )


def request_id(holder) -> str:
    origin, binding = holder.authority.origin, holder.binding
    return (
        "recovery-verification:"
        + sha256(
            rfc8785.dumps(
                [
                    binding.anchor.store_uuid,
                    binding.anchor.planning_ref,
                    binding.scope.story,
                    binding.attempt,
                    holder.authority.authority_id,
                    binding.identity,
                    binding.generation,
                    binding.session,
                    origin.work.model_dump(mode="json"),
                    origin.policy_digest,
                    origin.workflow_digest,
                    holder.work_pin.plan.model_dump(mode="json"),
                ]
            )
        ).hexdigest()
    )


def _read_artifacts(installation, execution, *, story, policy, command):
    from re import fullmatch

    from aitm_core.setup.journal import state_directory
    from aitm_core.store.workspace import read_stable_workspace
    from aitm_core.verification.deliverable_receipts import _launch_matches
    from aitm_core.verification.receipts import (
        VerificationReceipt,
        qualified_capture_bytes,
    )

    identity = execution.execution_id
    if fullmatch(r"[0-9a-f]{64}", identity) is None:
        raise ValueError("The recovery execution identity is invalid.")
    root = state_directory(installation.repository) / "verification" / "runs"
    content = {
        name: read_stable_workspace(root, f"{identity}/{name}")[0]
        for name in ("receipt.json", "manifest.json", "stdout.log", "stderr.log")
    }
    receipt = VerificationReceipt.model_validate_json(content["receipt.json"])
    if (
        qualified_capture_bytes(
            receipt, content["manifest.json"], execution, story=story, policy=policy
        )
        is None
        or not _launch_matches(receipt, command)
        or receipt.stdout_sha256 != sha256(content["stdout.log"]).hexdigest()
        or receipt.stderr_sha256 != sha256(content["stderr.log"]).hexdigest()
    ):
        raise ValueError("The retained recovery verification artifacts differ.")
    return receipt, content


def record_recovery_effect(service, admission, executed):
    """Mint an effect only from a positively observed effective native dispatch."""
    from aitm_core.models.evidence import RecoveryVerificationEffective

    observed = executed.observed
    if (
        not executed.effective
        or observed is None
        or (observed.phase, observed.outcome) != ("finished", "passed")
        or not service._published(executed.command)
    ):
        return None
    request = admission.request
    with service.workspace.lock():
        view = service._view(request)

        def observe():
            holder = service._check_recovery(request, view)
            history = service._history(view, request)
            if (
                not history
                or history[-1] != observed
                or service._receipt(view, request, history[0]) != admission
                or observed.admission_commit != admission.admission_commit
            ):
                raise BindingConflict("The exact completed recovery admission changed.")
            receipt, artifacts = _read_artifacts(
                service.installation,
                observed,
                story=request.story,
                policy=view.policy,
                command=view.checked.policy.config.test.command,
            )
            if receipt.request != request:
                raise BindingConflict("The recovery receipt uses a different request.")
            return holder, artifacts

        pinned = observe()
        holder, _ = pinned
        marker = RecoveryVerificationEffective(
            attempt=request.attempt,
            generation=request.generation,
            binding=request.binding,
            authority_id=holder.authority.authority_id,
            close_event=holder.opened.checkpoint.closure.id,
            reopen_event=holder.opened.event.id,
            holder_event=holder.holder_event,
            execution_id=observed.execution_id,
            request_id=observed.request_id,
            admission_commit=observed.admission_commit,
            capture_manifest=request.candidate.capture_manifest,
            receipt_proof=observed.proof,
            policy_digest=view.policy,
            workflow_digest=holder.opened.checkpoint.receipt.workflow.revision,
        )

        def confirm():
            if observe() != pinned:
                raise BindingConflict("The exact effective recovery proof changed.")

        path = story_event_path(request.story)
        operation = service._build(
            view,
            request,
            RECOVERY_EFFECT,
            marker,
            proof_reads=tuple(read for read in holder.reads if read.path != path),
        )
        command = service._commit(view, operation, confirm=confirm).command
        if not service._published(command):
            return command
        retained = service._view(request)
        raw = retained.graph.logs[path]
        matches = [
            event
            for line in raw.splitlines(keepends=True)
            if (event := validate_envelope(line)).operation_id == operation.operation_id
        ]
        if len(matches) != 1 or matches[0].type != RECOVERY_EFFECT:
            raise BindingConflict(
                "The effective recovery operation lacks exact readback."
            )
        from aitm_core.recovery import _authenticate_operation, _origin

        record, before, after, _ = _origin(
            service.installation,
            retained.snapshot,
            request.story,
            operation.operation_id,
        )
        _authenticate_operation(operation, record, before, after, raw)
        return command
