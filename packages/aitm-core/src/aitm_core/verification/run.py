"""Run one exact captured candidate through durable execution admission."""

from contextlib import ExitStack
from dataclasses import dataclass
from hashlib import file_digest
from json import dumps
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from aitm_core.events import UnavailableReducer
from aitm_core.execution.admission import AdmissionService, ExecutionRequest
from aitm_core.execution.executor import (
    ExecutionResult,
    Executor,
    ProcessOutcome,
    dispatch,
)
from aitm_core.ext.registry import load_extensions
from aitm_core.models.attempts import AttemptFact, BindingPurpose, Text
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.selection import SelectionRequest
from aitm_core.models.verification import (
    DELIVERABLE_ACTION,
    MANAGED_EXECUTOR,
    DeliverableVerificationSubject,
)
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.setup.journal import state_directory
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict, Workspace
from aitm_core.verification.capture import _discard, capture_inputs
from aitm_core.verification.deliverable_receipts import (
    current_check,
    read_deliverable_verification_receipt,
    read_observed_deliverable_receipt,
)
from aitm_core.verification.lanes import LaunchResources, select_lane
from aitm_core.verification.local_candidate import local_code
from aitm_core.verification.process import (
    NativeVerificationProcess,
    ProcessCleanupUnconfirmed,
    RunningVerification,
    VerificationProcess,
)
from aitm_core.verification.provision import provision, validate_environment
from aitm_core.verification.receipts import VerificationReceipt
from aitm_core.verification.recovery import (
    record_recovery_effect,
    recovery_launch_spent,
    replay_recovery_effect,
    require_recovery_holder,
)
from aitm_core.verification.recovery import request_id as recovery_request_id
from aitm_core.verification.run_filesystem import RUN_FILESYSTEM
from aitm_core.verification.selection import resolve_test_selection
from aitm_core.verification.spend import check_request_id

EXECUTOR = MANAGED_EXECUTOR


class DeliverableExecutionRequest(AttemptFact):
    subject: DeliverableVerificationSubject
    session: Text


@dataclass(frozen=True, slots=True)
class DeliverableVerificationResult:
    command: CommandResult
    execution_id: str | None = None
    proof: str | None = None


def _deliverable_basis(installation, workspace, checked, request):
    subject = request.subject
    repository = installation.repository
    with workspace.lock():
        binding = workspace.require(
            StoryRef(story=subject.story),
            subject.binding,
            subject.generation,
            request.session,
        )
        snapshot = repository.tip()
        if (
            binding.source != subject.source
            or snapshot.revision != checked.views.planning.observed_commit
        ):
            raise BindingConflict("The Spike binding or planning snapshot changed.")
        if installation.store.planning_remote is not None:
            shared = checked.views.shared
            if (
                shared is None
                or shared.status != ContinuityStatus.VERIFIED
                or shared.valid_tip != snapshot.revision
            ):
                raise AuthorityUnavailable(
                    "Shared Spike planning authority is unavailable."
                )
        try:
            _, spend = current_check(
                installation, snapshot, subject, checked.policy.source.digest
            )
        except ValueError as error:
            raise BindingConflict(str(error)) from error
    return binding, snapshot, spend


def prepare_deliverable_verification(
    installation: Installation,
    request: DeliverableExecutionRequest,
    *,
    offline: bool = False,
    ports: ServicePorts = ServicePorts(),
) -> CommandResult:
    operation = uuid4().hex
    capture = None
    try:
        checked = preflight_policy(installation, ports=ports)
        if checked.outcome != LocalOutcome.COMPLETED or checked.policy is None:
            raise AuthorityUnavailable("Current verification policy is unavailable.")
        binding, _, _ = _deliverable_basis(
            installation, Workspace(installation), checked, request
        )
        capture = capture_inputs(
            installation,
            binding,
            checked.policy,
            deliverable=request.subject.pin.artifact,
            checked=checked,
        )
        outcome = provision(
            installation, binding, checked.policy, capture, offline=offline
        )
        if outcome.status != "ready" or outcome.prepared is None:
            raise AuthorityUnavailable(
                outcome.reason or "The locked environment is unavailable."
            )
        prepared = outcome.prepared
        return CommandResult(
            operation_id=operation,
            local=LocalOutcome.COMPLETED,
            evidence=(
                dumps(
                    {
                        "environment": str(prepared.directory),
                        "identity": prepared.receipt.identity.digest,
                        "inventory": prepared.receipt.inventory_digest,
                    }
                ),
            ),
        )
    except BindingConflict as error:
        return CommandResult(
            operation_id=operation, local=LocalOutcome.REFUSED, evidence=(str(error),)
        )
    except (OSError, ValueError, GitCommandError, UnavailableReducer) as error:
        return CommandResult(
            operation_id=operation,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(str(error),),
        )
    finally:
        if capture is not None:
            _discard(capture.directory)


def run_deliverable_verification(
    installation: Installation,
    request: DeliverableExecutionRequest,
    *,
    retry: bool = False,
    ports: ServicePorts = ServicePorts(),
    process_runner: VerificationProcess | None = None,
) -> DeliverableVerificationResult:
    subject = request.subject
    return _run(
        installation,
        subject.story,
        subject.binding,
        subject.generation,
        request.session,
        ports=ports,
        process_runner=process_runner,
        deliverable=request,
        retry=retry,
    )


def _log_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verification_command(
    execution: ExecutionResult, receipt: Path | None
) -> CommandResult:
    command = execution.command
    local = command.local
    evidence = command.evidence
    if receipt is not None:
        evidence = (dumps({"receipt": str(receipt)}), *evidence)
    if local == LocalOutcome.COMPLETED:
        if receipt is None:
            local = LocalOutcome.UNAVAILABLE
            evidence = (*evidence, "The claimed launch has no qualified receipt.")
        elif not execution.effective:
            local = LocalOutcome.REFUSED
    return command.model_copy(update={"local": local, "evidence": evidence})


def run_verification(
    installation: Installation,
    story: int,
    binding_id: str,
    generation: int,
    session: str,
    *,
    ports: ServicePorts = ServicePorts(),
    process_runner: VerificationProcess | None = None,
) -> CommandResult:
    return _run(
        installation,
        story,
        binding_id,
        generation,
        session,
        ports=ports,
        process_runner=process_runner,
    ).command


def _run(
    installation,
    story,
    binding_id,
    generation,
    session,
    *,
    ports,
    process_runner,
    deliverable=None,
    retry=False,
) -> DeliverableVerificationResult:
    operation = uuid4().hex

    def result(local: LocalOutcome, reason: str, pending: tuple[str, ...] = ()):
        return DeliverableVerificationResult(
            CommandResult(
                operation_id=operation, local=local, pending=pending, evidence=(reason,)
            )
        )

    capture = None
    cleanup_confirmed = True
    try:
        checked = preflight_policy(installation, ports=ports)
        policy = checked.policy
        if checked.outcome != LocalOutcome.COMPLETED or policy is None:
            return result(
                LocalOutcome.UNAVAILABLE, "Current verification policy is unavailable."
            )
        test = policy.config.test
        lane = select_lane(test.assurance)
        capability = lane.probe()
        if capability.assurance != test.assurance:
            return result(LocalOutcome.UNAVAILABLE, capability.reason, ("lane-probe",))

        workspace = Workspace(installation)
        subject = deliverable.subject if deliverable is not None else None
        request_id = operation
        selection = None
        recovery = None
        if subject is None:
            with workspace.lock():
                binding = workspace.require(
                    StoryRef(story=story), binding_id, generation, session
                )
            if binding.purpose == BindingPurpose.EVIDENCE:
                with workspace.lock():
                    replay = replay_recovery_effect(installation, binding, ports)
                if replay is not None:
                    return DeliverableVerificationResult(replay)
                recovery = require_recovery_holder(
                    installation, checked, installation.repository.tip(), binding
                )
                capture = capture_inputs(installation, binding, policy, checked=checked)
                request_id = recovery_request_id(recovery)
                command = test.command
            else:
                capture = capture_inputs(installation, binding, policy)
                if binding.source is None:
                    return result(
                        LocalOutcome.REFUSED,
                        "The exact selection baseline is unavailable.",
                    )
                registry = (
                    load_extensions(policy, ports.extension_declarations)
                    if test.selection is not None
                    else None
                )
                selection = resolve_test_selection(
                    SelectionRequest(base=binding.source, manifest=capture.manifest),
                    policy,
                    registry,
                )
                command = selection.command
                if command is None:
                    outcome = (
                        LocalOutcome.UNAVAILABLE
                        if selection.mode == "hold"
                        else LocalOutcome.REFUSED
                    )
                    return result(
                        outcome,
                        selection.model_dump_json(),
                        ("test-selection",) if selection.mode == "hold" else (),
                    )
        else:
            binding, snapshot, spend = _deliverable_basis(
                installation, workspace, checked, deliverable
            )
            capture = capture_inputs(
                installation,
                binding,
                policy,
                deliverable=subject.pin.artifact,
                checked=checked,
            )
            if spend.effective is not None:
                proof = spend.effective.receipt_proof
                restored = read_deliverable_verification_receipt(
                    installation,
                    snapshot=snapshot,
                    subject=subject,
                    policy_digest=policy.source.digest,
                    proof=proof,
                )
                if (
                    restored is None
                    or restored.capture_manifest != capture.manifest.digest
                    or installation.repository.tip() != snapshot
                ):
                    return result(
                        LocalOutcome.UNAVAILABLE,
                        "The effective check receipt is unavailable.",
                    )
                identity = restored.request.execution_id
                return DeliverableVerificationResult(
                    CommandResult(
                        operation_id=identity,
                        local=LocalOutcome.COMPLETED,
                        publication=PublicationOutcome.VERIFIED
                        if installation.store.planning_remote is not None
                        else PublicationOutcome.NOT_APPLICABLE,
                    ),
                    identity,
                    proof,
                )
            store = installation.store
            slot = subject.slot(
                store.store_uuid, store.planning_ref, policy.source.digest
            )
            request_id = check_request_id(slot, spend.next_ordinal(retry=retry))
            command = subject.command
        prepared = provision(installation, binding, policy, capture, offline=True)
        environment = prepared.prepared
        if environment is None:
            return result(
                LocalOutcome.UNAVAILABLE,
                prepared.reason or "Run aitm test prepare first.",
            )

        def inputs_current():
            return (
                validate_environment(
                    installation, binding, policy, capture, environment
                ).status
                == "ready"
            )

        def verify_capture(candidate):
            return candidate.candidate == capture.candidate and inputs_current()

        request = ExecutionRequest(
            story=story,
            attempt=capture.manifest.attempt,
            generation=generation,
            binding=binding_id,
            session=session,
            request_id=request_id,
            action_key=DELIVERABLE_ACTION
            if subject is not None
            else "core.verify.local-pre-push",
            executor=EXECUTOR,
            candidate=capture.candidate,
            deliverable_subject=subject,
            recovery_authority_id=recovery.authority.authority_id
            if recovery is not None
            else None,
        )
        with ExitStack() as resources:
            scratch = TemporaryDirectory(prefix="aitm-verification-", delete=False)
            resources.callback(lambda: scratch.cleanup() if cleanup_confirmed else None)
            launch = lane.command(
                LaunchResources(capture, environment, Path(scratch.name), command)
            )
            service = AdmissionService(
                installation, ports=ports, verify_capture=verify_capture
            )
            if recovery is not None:
                current = service._view(request)
                service._history(current, request)
                if recovery_launch_spent(request, current.attempt):
                    return result(
                        LocalOutcome.REFUSED,
                        "The recovery verification launch is already spent.",
                    )
            decision = (
                service.admit(request)
                if subject is None
                else service.admit(request, allow_deliverable_retry=retry)
            )
            admission = decision.admission
            if admission is None:
                return DeliverableVerificationResult(decision.command)
            logs = state_directory(installation.repository) / "verification" / "runs"
            RUN_FILESYSTEM.ensure_runs(logs)
            directory = logs / request.execution_id
            if recovery is None:
                RUN_FILESYSTEM.create_run(directory)
            stdout = directory / "stdout.log"
            stderr = directory / "stderr.log"
            receipt_path = directory / "receipt.json"
            running = None

            def start(_request):
                nonlocal running
                if recovery is not None:
                    RUN_FILESYSTEM.create_run(directory)
                runner = (
                    process_runner
                    if process_runner is not None
                    else NativeVerificationProcess()
                )
                running = runner.start(launch, stdout, stderr)
                finish = (
                    running.finish
                    if isinstance(running, RunningVerification)
                    else running
                )

                def wait():
                    process = finish()
                    code = process.returncode
                    verdict = "passed" if code == 0 else "failed"
                    if process.failure is not None or not inputs_current():
                        verdict = "diagnostic"
                    receipt = VerificationReceipt(
                        request=request,
                        admission_commit=admission.admission_commit,
                        source=request.candidate.source,
                        capture_manifest=capture.manifest.digest,
                        policy_digest=policy.source.digest,
                        environment_identity=environment.receipt.identity.digest,
                        environment_inventory=environment.receipt.inventory_digest,
                        selected_assurance=test.assurance,
                        proven_assurance=capability.assurance,
                        command=launch.argv,
                        selection=selection,
                        result=verdict,
                        exit_code=code,
                        stdout_sha256=_log_digest(stdout),
                        stderr_sha256=_log_digest(stderr),
                    )
                    proof = receipt.retain(receipt_path, capture.manifest)
                    return ProcessOutcome(
                        "passed" if verdict == "passed" else "failed", proof
                    )

                return wait

            try:
                executed = dispatch(service, admission, Executor(EXECUTOR, start))
            finally:
                if isinstance(running, RunningVerification):
                    cleanup_confirmed = False
                    try:
                        running.discard()
                    except Exception as error:
                        raise ProcessCleanupUnconfirmed(
                            f"Preserved verification scratch at {scratch.name} and capture "
                            f"at {capture.directory} because process cleanup could not be "
                            f"confirmed. {error}"
                        ) from error
                    cleanup_confirmed = True
            command = verification_command(
                executed, receipt_path if receipt_path.is_file() else None
            )
            if recovery is not None:
                durable = record_recovery_effect(service, admission, executed)
                if durable is not None:
                    if not service._published(durable):
                        return DeliverableVerificationResult(durable)
                    command = command.model_copy(
                        update={
                            "operation_id": durable.operation_id,
                            "publication": durable.publication,
                        },
                    )
                return DeliverableVerificationResult(command)
            if not executed.effective or executed.observed is None:
                return DeliverableVerificationResult(command)
            observed = executed.observed
            if subject is None:
                if (
                    installation.code_remote is None
                    and installation.code_remote_ref is None
                    and policy.config.providers.githost == "none"
                ):
                    retained = service._view(request)
                    life = retained.graph.stories[story]
                    if local_code(installation, policy, life.kind):
                        durable = service._record_local_effective(admission, observed)
                        if not service._published(durable):
                            return DeliverableVerificationResult(durable)
                return DeliverableVerificationResult(command)

            def authenticate_receipt():
                return (
                    read_observed_deliverable_receipt(
                        installation, observed, subject, policy.source.digest
                    )
                    is not None
                )

            durable = service._record_effective(
                admission, observed, authenticate_receipt
            )
            if not service._published(durable):
                return DeliverableVerificationResult(durable)
            if (
                read_deliverable_verification_receipt(
                    installation,
                    snapshot=installation.repository.tip(),
                    subject=subject,
                    policy_digest=policy.source.digest,
                    proof=observed.proof,
                )
                is None
            ):
                return result(
                    LocalOutcome.UNAVAILABLE,
                    "The durable effective check receipt could not be verified.",
                )
            return DeliverableVerificationResult(
                command, request.execution_id, observed.proof
            )
    except BindingConflict as error:
        return result(LocalOutcome.REFUSED, str(error))
    except (OSError, ValueError, GitCommandError, UnavailableReducer) as error:
        return result(LocalOutcome.UNAVAILABLE, str(error))
    finally:
        if capture is not None and cleanup_confirmed:
            _discard(capture.directory)
