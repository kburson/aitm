"""Run one exact captured candidate through durable execution admission."""

from contextlib import ExitStack
from hashlib import file_digest
from json import dumps
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from aitm_core.execution.admission import AdmissionService, ExecutionRequest
from aitm_core.execution.executor import (
    ExecutionResult,
    Executor,
    ProcessOutcome,
    dispatch,
)
from aitm_core.ext.registry import load_extensions
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.selection import SelectionRequest
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.setup.journal import state_directory
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import BindingConflict, Workspace
from aitm_core.verification.capture import _discard, capture_inputs
from aitm_core.verification.lanes import LaunchResources, select_lane
from aitm_core.verification.process import (
    NativeVerificationProcess,
    ProcessCleanupUnconfirmed,
    RunningVerification,
    VerificationProcess,
)
from aitm_core.verification.provision import provision, validate_environment
from aitm_core.verification.receipts import VerificationReceipt
from aitm_core.verification.run_filesystem import RUN_FILESYSTEM
from aitm_core.verification.selection import resolve_test_selection

EXECUTOR = "core.managed-verification/v1"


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
    operation = uuid4().hex

    def result(local: LocalOutcome, reason: str, pending: tuple[str, ...] = ()):
        return CommandResult(
            operation_id=operation, local=local, pending=pending, evidence=(reason,)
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
        with workspace.lock():
            binding = workspace.require(
                StoryRef(story=story), binding_id, generation, session
            )
        capture = capture_inputs(installation, binding, policy)
        if binding.source is None:
            return result(
                LocalOutcome.REFUSED, "The exact selection baseline is unavailable."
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
        if selection.command is None:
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
            request_id=operation,
            action_key="core.verify.local-pre-push",
            executor=EXECUTOR,
            candidate=capture.candidate,
        )
        with ExitStack() as resources:
            scratch = TemporaryDirectory(prefix="aitm-verification-", delete=False)
            resources.callback(lambda: scratch.cleanup() if cleanup_confirmed else None)
            launch = lane.command(
                LaunchResources(
                    capture, environment, Path(scratch.name), selection.command
                )
            )
            service = AdmissionService(
                installation, ports=ports, verify_capture=verify_capture
            )
            decision = service.admit(request)
            admission = decision.admission
            if admission is None:
                return decision.command
            logs = state_directory(installation.repository) / "verification" / "runs"
            RUN_FILESYSTEM.ensure_runs(logs)
            directory = logs / request.execution_id
            RUN_FILESYSTEM.create_run(directory)
            stdout = directory / "stdout.log"
            stderr = directory / "stderr.log"
            receipt_path = directory / "receipt.json"
            running = None

            def start(_request):
                nonlocal running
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
            return verification_command(
                executed, receipt_path if receipt_path.is_file() else None
            )
    except BindingConflict as error:
        return result(LocalOutcome.REFUSED, str(error))
    except (OSError, ValueError, GitCommandError) as error:
        return result(LocalOutcome.UNAVAILABLE, str(error))
    finally:
        if capture is not None and cleanup_confirmed:
            _discard(capture.directory)
