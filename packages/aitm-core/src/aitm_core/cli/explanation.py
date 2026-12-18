"""Read one transition from the pinned workflow without dispatching any operation."""

from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from shlex import join

from aitm_core.cli.read import ExplainEvidence, ExplainGuard
from aitm_core.config import PolicyUnavailable, _committed_file
from aitm_core.events import UnavailableReducer
from aitm_core.ext.directives import DirectiveSnapshot, DirectiveView, resolve_directive
from aitm_core.ext.registry import RegistryStatus, load_extensions
from aitm_core.machine.guards import SPIKE_REGISTRATION, GuardDecision, core_guard
from aitm_core.machine.local_pickup import (
    local_pickup_installation,
    observe_local_pickup,
)
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import load_profile
from aitm_core.machine.slots import WORKFLOW_BUILTINS
from aitm_core.machine.transitions import (
    TransitionExplanation,
    TransitionRequest,
    _read,
    explain,
)
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
from aitm_core.services import (
    ServicePorts,
    UnavailablePort,
    backend,
    policy,
    preflight_policy_observation,
)
from aitm_core.store.backend import Snapshot
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.workspace import BindingConflict, Workspace
from aitm_core.verification.local_candidate import (
    LocalCandidateBasis,
    local_candidate_slot,
    local_code,
    qualify_local_guard,
)


def evaluate_registration_guard(call, installation, binding, checked):
    """Keep the guard injectable without loading deliverable machinery on every read."""
    from aitm_core.deliverables import evaluate_registration_guard as evaluate

    return evaluate(call, installation, binding, checked)


def _command(story: int, details: TransitionExplanation, binding: Binding | None):
    if details.target is None or details.operation not in (
        None,
        HOSTED_DELIVERY.start,
        HOSTED_DELIVERY.finalize,
    ):
        return (), ()
    closing = details.operation == HOSTED_DELIVERY.finalize
    words = ("aitm", "signoff" if closing else "promote", str(story))
    required = ()
    if not closing:
        words += ("--target", details.target)
    allowed_purposes = (
        (BindingPurpose.IMPLEMENTATION,)
        if closing
        else (
            BindingPurpose.PLANNING,
            BindingPurpose.IMPLEMENTATION,
            BindingPurpose.DELIVERABLE,
        )
    )
    if binding is None or binding.purpose not in allowed_purposes:
        words += (
            "--binding",
            "<binding>",
            "--generation",
            "<generation>",
            "--session",
            "<session>",
        )
        required += ("binding", "generation", "session")
    else:
        words += (
            "--binding",
            binding.identity,
            "--generation",
            str(binding.generation),
            "--session",
            binding.session,
        )
    if closing:
        words += ("--retro", "<retrospective>", "--confidence", "<confidence>")
        required += ("retrospective", "confidence")
    return words, required


def _current_directives(
    request: TransitionRequest, snapshot: Snapshot, repository: Repository
) -> tuple[tuple[DirectiveView, ...], tuple[str, ...]]:
    profile = request.profile
    if not any(state.action for state in profile.states):
        return (), ()
    try:
        _, _, _, lifecycle = _read(request, snapshot)
    except (GitCommandError, OSError, UnavailablePort, UnavailableReducer, ValueError):
        return (), ()
    current = lifecycle.workflow_state
    if (current.workflow_id, current.revision) != (profile.id, profile.source.digest):
        return (), ()
    state = next((item for item in profile.states if item.id == current.state_id), None)
    if state is None:
        return (), ()

    registry = request.registry
    committed = DirectiveSnapshot(profile.source, partial(_committed_file, repository))
    views = []
    messages = []
    for identifier in state.action:
        declaration = registry.directive_declaration(identifier)
        if declaration is None:
            resolution = registry.resolve(identifier)
            if resolution.status is RegistryStatus.MISSING:
                messages.append(
                    f"Configured action {identifier} is {resolution.status}. {resolution.reason}"
                )
            continue
        scope = declaration.slot.scope
        if (scope.state_ids and state.id not in scope.state_ids) or (
            scope.story_kinds and lifecycle.kind not in scope.story_kinds
        ):
            continue
        view = resolve_directive(
            registry, committed, identifier, version=declaration.slot.version
        )
        views.append(view)
        if view.content is None:
            messages.append(f"Directive {identifier} is {view.status}. {view.reason}")
        else:
            content = view.content
            messages.extend(
                (
                    f"Directive {identifier} from {content.path} at {content.revision}.",
                    content.markdown,
                )
            )
    return tuple(views), tuple(messages)


def explain_installed(
    identity: str,
    story: int,
    snapshot: Snapshot,
    installation: Installation,
    views: RefreshedViews,
) -> tuple[ExplainEvidence | None, tuple[str, ...]]:
    try:
        checked = preflight_policy_observation(installation, views)
        selected = checked.policy or policy(installation, views)
        profile = load_profile(selected)
    except (PolicyUnavailable, ValueError) as error:
        return None, (f"Transition explanation is unavailable. {error}",)
    workspace = Workspace(installation)
    scope = StoryRef(story=story)
    local_pickup = local_pickup_installation(installation)
    pickup_lease = None
    custody_hold = None
    try:
        pickup_lease = workspace.lookup(scope)
    except BindingConflict as error:
        custody_hold = GuardDecision(
            "blocked", "local-pickup-custody-conflict", str(error)
        )
    except (GitCommandError, OSError) as error:
        if not local_pickup:
            raise
        custody_hold = GuardDecision(
            "unavailable", "local-pickup-evidence-unavailable", str(error)
        )
    binding = pickup_lease
    repo = installation.repository
    if binding is not None and (
        not binding.active or Path(binding.worktree).resolve() != repo.root.resolve()
    ):
        binding = None
    source = None
    if (
        binding is not None
        and binding.purpose != BindingPurpose.DELIVERABLE
        and binding.source is not None
        and binding.branch is not None
        and not selected.writes_fenced
        and views.code_freshness in (Freshness.FRESH, Freshness.LOCAL_ONLY)
    ):
        try:
            if (
                repo.try_read_exact_ref(binding.branch) == binding.source.commit
                and repo.commit_tree_oid(binding.source.commit) == binding.source.tree
            ):
                source = binding.source
        except (GitCommandError, OSError):
            if not local_pickup:
                raise
    if binding is not None and binding.purpose == BindingPurpose.DELIVERABLE:
        from aitm_core.store.deliverable_binding import observe_deliverable_source
        from aitm_core.store.workspace import AuthorityUnavailable

        try:
            workspace = Workspace(installation)
            with workspace.lock():
                if (
                    workspace.require(
                        binding.scope,
                        binding.identity,
                        binding.generation,
                        binding.session,
                    )
                    == binding
                    and binding.source is not None
                ):
                    source = observe_deliverable_source(
                        installation,
                        binding.source,
                        checked=checked,
                    )
        except (AuthorityUnavailable, BindingConflict):
            source = None
    ports = ServicePorts()
    registry = load_extensions(
        selected,
        ports.extension_declarations,
        builtins=WORKFLOW_BUILTINS,
    )
    kind, exit_guard = ports.workflow_guard_ports(source)

    def observe_pickup(call):
        if custody_hold is not None:
            return custody_hold
        with workspace.lock():
            return observe_local_pickup(
                workspace, pickup_lease, call, views=views, policy=selected
            ).guard(call)

    def guard(call):
        signing = (
            call.identifier
            in (HOSTED_DELIVERY.closeout_guard, HOSTED_DELIVERY.terminal_guard)
            and call.edge.operation == HOSTED_DELIVERY.finalize
        )
        if (
            signing or call.identifier == HOSTED_DELIVERY.delivered_guard
        ) and local_code(installation, selected, call.story.kind):
            from aitm_core.evidence import local_delivery_guard

            return local_delivery_guard(
                call, workspace, binding, checked, profile, signing=signing
            )
        if local_candidate_slot(installation, selected, profile, call):
            with workspace.lock():
                local = qualify_local_guard(installation, binding, checked, call)
            return (
                local.guard(call.phase)
                if isinstance(local, LocalCandidateBasis)
                else local
            )
        if call.identifier == SPIKE_REGISTRATION:
            return evaluate_registration_guard(
                call,
                installation,
                binding,
                checked,
            )
        if (
            call.story.kind == "spike"
            and call.identifier == HOSTED_DELIVERY.candidate_guard
        ):
            return GuardDecision(
                "unavailable", "installed-deliverable-qualification-required"
            )
        if (
            call.identifier == HOSTED_DELIVERY.pickup_guard
            and call.story.kind != "epic"
            and source is None
        ):
            return GuardDecision("unavailable", "current-bound-source-unavailable")
        return core_guard(
            call,
            leaf_hours=selected.config.limits.leaf_agent_hours,
            kind_requirements=kind,
            story_exit_guards=exit_guard,
        )

    request = TransitionRequest(
        story=story,
        operation_id=identity,
        owner=OperationOwner(
            actor=EventActor(
                kind="tool",
                harness="aitm-cli",
                session=binding.session if binding is not None else None,
            ),
            binding=binding.identity if binding is not None else None,
            generation=binding.generation if binding is not None else None,
        ),
        at=datetime.now(UTC).isoformat(),
        backend=backend(installation.repository, installation.store),
        profile=profile,
        registry=registry,
        policy_digest=selected.source.digest,
        mode=selected.config.enforcement.mode,
        guard=guard,
        allowance_millis=max(
            1, round(selected.config.limits.leaf_agent_hours * 3_600_000)
        ),
        source=source,
        binding_ref=binding.branch if binding is not None else None,
        binding_attempt=binding.attempt if binding is not None else None,
        deliverable_binding=binding
        if binding is not None and binding.purpose == BindingPurpose.DELIVERABLE
        else None,
        deliverable_authority=(installation.store.store_uuid, repo.ref),
        latest_snapshot=lambda: snapshot,
        housekeeping_installation=installation,
        local_pickup=observe_pickup if local_pickup else None,
    )
    details = explain(request)
    guards = tuple(
        ExplainGuard(
            guard=row.guard,
            slot=row.slot,
            status="pass"
            if row.ok
            else "unknown"
            if row.code.startswith("unavailable:")
            else "fail",
            code=row.code if row.ok else row.code.partition(":")[2],
            reason=row.reason,
        )
        for row in details.guards
    )
    command, required = _command(story, details, binding)
    directives, directive_messages = _current_directives(request, snapshot, repo)
    result = ExplainEvidence(
        workflow=profile.id,
        workflow_revision=profile.source.digest,
        policy_revision=selected.revision,
        policy_digest=selected.source.digest,
        mode=selected.config.enforcement.mode,
        source=details.source,
        target=details.target,
        operation=details.operation,
        outcome=details.outcome,
        reason=details.reason,
        guards=guards,
        pending_actions=details.pending_actions,
        next_command=command,
        required_inputs=required,
        directives=directives,
    )
    messages = ()
    if details.target is not None:
        messages += (f"Pinned transition {details.source} → {details.target}.",)
    messages += tuple(
        f"{item.guard} {item.status} ({item.reason or item.code})." for item in guards
    )
    if details.reason:
        messages += (details.reason,)
    if command:
        messages += (f"Next command {join(command)}",)
    if details.pending_actions:
        messages += ("Actions after promotion: " + ", ".join(details.pending_actions),)
    return result, (*messages, *directive_messages)


def audit_installed(story, snapshot, installation, views):
    """Only explicit audit requests can resolve a live backlog reader."""
    from dataclasses import replace

    from aitm_core.events import core_reducers, fold
    from aitm_core.housekeeping.audit import audit
    from aitm_core.housekeeping.routes import retained
    from aitm_core.models.common import LocalOutcome
    from aitm_core.models.events import validate_envelope
    from aitm_core.models.operations import story_event_path
    from aitm_core.services import ServicePorts
    from aitm_core.signoff import CloseReceipt, _close_path

    repo = installation.repository
    path = story_event_path(story)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    life = fold(raw.splitlines(keepends=True), core_reducers()).domains["lifecycle"]
    terminal = life.workflow_state.terminal
    try:
        checked = preflight_policy_observation(installation, views)
        if checked.policy is None:
            raise ValueError("unavailable policy")
        if terminal:
            from aitm_core.store.git_backend import _Record, _record_path

            event = next(
                e
                for line in reversed(raw.splitlines(keepends=True))
                if (e := validate_envelope(line)).type == "core.state.changed"
            )
            op_path = _record_path(event.operation_id)
            origin = repo.record_origin(snapshot, op_path)
            op_raw = repo.read_blobs(origin.tree, (op_path,))[op_path]
            op = _Record.model_validate_json(op_raw)
            if (
                op.command.operation_id != event.operation_id
                or op.command.local != LocalOutcome.COMPLETED
                or op.base != repo.parent(origin)
                or not op.authorization
                or not op.authorization.allowed
                or op_raw != repo.read_blobs(snapshot.tree, (op_path,))[op_path]
            ):
                raise ValueError("terminal operation proof changed")
            if event.data["disposition"] == "delivered":
                path = _close_path(story, event.operation_id)
                close = CloseReceipt.model_validate_json(
                    repo.read_blobs(snapshot.tree, (path,))[path]
                )
                if (
                    close.story != story
                    or close.operation != event.operation_id
                    or close.workflow != life.workflow_state
                ):
                    raise ValueError("foreign terminal receipt")
                if close.content != repo.read_blobs(origin.tree, (path,))[path]:
                    raise ValueError("terminal receipt changed")
                retained(repo, snapshot, close)
        if installation.issuer.backlog == "local":
            return LocalOutcome.COMPLETED, (
                "Local native state checked. No external board configured.",
            )
        registry = load_extensions(checked.policy)
        ext = registry.extension_status(installation.issuer.backlog).registration
        factory = getattr(ext, "backlog_factory", None)
        reader = getattr(factory(), "housekeeping_audit", None) if factory else None
        if not callable(reader):
            raise ValueError("no trusted external audit reader")
        scope, port = reader(story)
        if (
            scope.installation != installation.store.store_uuid
            or scope.story != story
            or scope.repo != installation.code_repository
            or scope.mode != "hosted"
        ):
            raise ValueError("foreign audit scope")
        if checked.policy.source.path in (
            "aitm.default.toml",
            "aitm.user.toml",
        ) and not callable(getattr(port, "drift_decisions", None)):
            raise ValueError("missing baseline comparison")
        report = audit(
            replace(scope, outcome="delivered" if terminal else "open"),
            ServicePorts(housekeeping=port),
        )
        statuses = {r.decision.status for r in report.results}
        outcome = (
            LocalOutcome.UNAVAILABLE
            if "unavailable" in statuses
            else LocalOutcome.COMPLETED
            if report.ok
            else LocalOutcome.REFUSED
        )
        return outcome, tuple(
            r.decision.reason or r.decision.code for r in report.results
        )
    except (
        ValueError,
        OSError,
        RuntimeError,
        KeyError,
        TypeError,
        StopIteration,
    ) as exc:
        return LocalOutcome.UNAVAILABLE, (f"Housekeeping audit unavailable: {exc}",)


def reconciliation_host(installation, views, revision, story):
    checked = preflight_policy_observation(installation, views)
    if checked.policy is None:
        raise ValueError("unavailable policy")
    registry = load_extensions(checked.policy)
    ext = registry.extension_status(installation.issuer.backlog).registration
    factory = getattr(ext, "backlog_factory", None)
    resolve = getattr(factory(), "housekeeping_operator", None) if factory else None
    if not callable(resolve):
        raise ValueError("authorized housekeeping session required")
    return resolve(installation, revision, story)
