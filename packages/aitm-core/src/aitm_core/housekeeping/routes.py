"""One route walk, separate from the fixed terminal event and operation schemas."""

import json
from dataclasses import asdict, dataclass, replace
from hashlib import sha256

from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import story_event_path
from aitm_core.providers.housekeeping import Hold
from aitm_core.providers.local import LocalProjection

from .basis import local_basis
from .operations import Intent, digest, encode, reconcile, root

BLOCKED = "core.closeout.update-blocked"


def selected(profile, source, target, *, reverse=False):
    states = {s.id: s for s in profile.states}
    slots = tuple(
        (phase, key)
        for phase, keys in (
            ("onExit", states[source].on_exit),
            ("onEnter", states[target].on_enter),
        )
        for key in keys
        if key in CHECKS
    )
    if reverse and not any(key == BLOCKED for _, key in slots):
        return (("onExit", BLOCKED), *slots)
    return slots


def manifest_path(story, operation):
    return f"{root(story)}/{digest(operation)}.json"


def verify_manifest(read, story, operation, pin, workflow, policy):
    raw = read(manifest_path(story, operation))
    if not raw or sha256(raw).hexdigest() != pin:
        raise Hold("missing or changed housekeeping manifest")
    record = json.loads(raw)
    scope = record["scope"]
    if (
        (record["operation"], scope["story"], scope["workflow"], scope["policy"])
        != (operation, story, workflow, policy)
        or not record["results"]
        or any(r["decision"]["status"] != "pass" for r in record["results"])
    ):
        raise Hold("unbound housekeeping manifest")
    return record


def child_records(graph, children, journal, profile, policy):
    from aitm_core.signoff import CloseReceipt, _close_path

    pending = list(children)
    seen = set()
    proofs = []
    current = []
    while pending:
        child = pending.pop()
        if child in seen:
            continue
        seen.add(child)
        life = graph.stories[child]
        if (
            not life.workflow_state.terminal
            or life.workflow_state.revision != profile.source.digest
        ):
            raise Hold(f"child {child} has no current terminal proof")
        raw = graph.logs[story_event_path(child)]
        event = next(
            validate_envelope(line)
            for line in reversed(raw.splitlines(keepends=True))
            if json.loads(line)["type"] == "core.state.changed"
        )
        op = event.operation_id
        required = tuple(
            k
            for _, k in selected(
                profile,
                life.transitions[-1].from_state.state_id,
                profile.lifecycle.terminal,
            )
        )
        confirmed = ()
        if required:
            value = journal.read(_close_path(child, op))
            if not value:
                raise Hold(f"child {child} missing close receipt")
            receipt = CloseReceipt.model_validate_json(value)
            record = verify_manifest(
                journal.read,
                child,
                op,
                receipt.housekeeping,
                profile.source.digest,
                policy,
            )
            confirmed = tuple(r["decision"]["code"] for r in record["results"])
            for result in record["results"]:
                for delta in result["comparisons"]:
                    target = delta["target"]
                    field = target["field"]
                    if field in (
                        "actual",
                        "actual-coverage",
                        "disposition",
                        "cost",
                        "linked-pr",
                        "blocked",
                    ):
                        path = f"{root(child)}/local/{digest((record['scope']['installation'], target['story'], field))}.json"
                        value = journal.read(path)
                        actual = (
                            json.loads(value)
                            if value
                            else ([] if field in ("blocked", "linked-pr") else None)
                        )
                        if actual != delta["desired"]:
                            raise Hold(f"child {child} drifted {field}")
        nested = life.relationships.children if life.kind == "epic" else ()
        proofs.append((child, op, policy, required, nested))
        current.append((child, op, policy, True, confirmed))
        pending.extend(nested)
    return tuple(proofs), tuple(current)


class Traversal:
    def __init__(
        self, basis, calls, journal, operation, ports, registry, restricted=False
    ):
        for call in calls:
            slot = registry.resolve(
                call.identifier, version=1, placement=call.phase
            ).registration
            if slot is None or slot.version != 1:
                raise Hold(f"{call.identifier} registration unavailable")
        self.intent = Intent(
            basis.scope, operation, calls, basis.accepted, journal, restricted
        )
        self.ports = ports
        self.results = []

    def step(self, identifier, phase):
        index = len(self.results)
        call = self.intent.calls[index]
        if (identifier, phase) != (call.identifier, call.phase):
            raise Hold("housekeeping traversal changed")
        updated = tuple(
            CHECKS[c.identifier].target
            for c in self.intent.calls[:index]
            if CHECKS[c.identifier].target
        )
        report = reconcile(
            replace(self.intent, calls=(call,), updated=updated, offset=index),
            self.ports,
        )
        result = report.results[0]
        if report.ok:
            self.results.append(result)
        return result.decision

    def run(self):
        self.results.clear()
        for call in self.intent.calls:
            decision = self.step(call.identifier, call.phase)
            if decision.status != "pass":
                return decision
        return GuardDecision("pass", "housekeeping-current")

    def seal(self):
        i = self.intent
        if len(self.results) != len(i.calls):
            raise Hold("incomplete housekeeping traversal")
        for result in self.results:
            for comparison in result.comparisons:
                if (
                    self.ports.housekeeping.observe(i.scope, comparison.target)
                    != comparison.prior
                ):
                    raise Hold(f"housekeeping drift: {comparison.target}")
        record = dict(
            operation=i.operation,
            scope=asdict(i.scope),
            results=[asdict(r) for r in self.results],
        )
        path = manifest_path(i.scope.story, i.operation)
        old = i.journal.read(path)
        if not old:
            i.journal.put(i.scope, path, record)
        elif old != encode(record):
            raise Hold("manifest changed, reconcile prior intent")
        return digest(record)


@dataclass(frozen=True)
class Request:
    installation: object
    profile: object
    life: object
    raw: bytes
    edge: object
    owner: object
    operation: str
    policy: str
    generation: int
    revision: str
    outcome: str
    slots: tuple
    proof: object = None
    aggregate: object = None
    retro: object = None


def start(request, journal, ports, registry, restricted=False):
    if not request.slots:
        return None
    if ports.housekeeping_basis is not None:
        basis = ports.housekeeping_basis(request)
    elif request.installation and request.installation.issuer.backlog == "local":
        basis, observed = local_basis(request, journal)
        ports = replace(ports, housekeeping=LocalProjection(journal, observed))
    else:
        raise Hold(f"{request.slots[0][1]} trusted housekeeping source unavailable")
    s = basis.scope
    if (s.story, s.policy, s.workflow, s.outcome, s.generation) != (
        request.life.story_id,
        request.policy,
        request.profile.source.digest,
        request.outcome,
        request.generation,
    ):
        raise Hold("housekeeping source mismatch")
    if request.installation and (
        s.installation != request.installation.store.store_uuid
        or (s.mode == "local") != (request.installation.issuer.backlog == "local")
    ):
        raise Hold("foreign installation evidence")
    calls = tuple(
        GuardCall(
            key, 1, phase, journal.snapshot, request.life, request.edge, {}, s.policy
        )
        for phase, key in request.slots
    )
    return Traversal(
        basis, calls, journal, request.operation, ports, registry, restricted
    )


def retained(repo, snapshot, receipt):
    """Verify both the original close parent and current immutable evidence."""
    from aitm_core.store.git_backend import _record_path

    if receipt.housekeeping is None:
        return None
    origin = repo.record_origin(snapshot, _record_path(receipt.operation))
    parent = repo.read_tree(repo.parent(origin))
    for current in (parent, snapshot):
        record = verify_manifest(
            lambda p: repo.read_blobs(current.tree, (p,))[p],
            receipt.story,
            receipt.operation,
            receipt.housekeeping,
            receipt.workflow.revision,
            receipt.policy,
        )
        if record["scope"]["generation"] != receipt.generation:
            raise Hold("stale housekeeping generation")
    return record


def installed_journal(installation, snapshot, owner, ports, require):
    from aitm_core.models.operations import AuthorityOrigin, WriteAuthorization
    from aitm_core.services import backend, mutate

    from .operations import Journal

    def commit(op, expected):
        def authorize(candidate, change):
            return WriteAuthorization(
                allowed=(candidate, change) == (owner, op.change) and require(),
                origin=AuthorityOrigin.REGISTERED,
            )

        return mutate(
            installation,
            op,
            expected,
            ports=replace(ports, write_authorization=authorize),
        )

    return Journal(
        backend(installation.repository, installation.store, ports=ports),
        snapshot,
        owner,
        commit,
    )


def close_route(
    view,
    profile,
    edge,
    identity,
    basis,
    aggregate,
    retro,
    disposition,
    generation,
    recovery,
):
    from aitm_core.ext.registry import load_extensions
    from aitm_core.machine.obligations import HOSTED_DELIVERY, validate_profile
    from aitm_core.machine.slots import WORKFLOW_BUILTINS

    authority = view.authority
    installation = authority.workspace.installation
    ports = authority.ports
    registry = load_extensions(
        view.policy, ports.extension_declarations, builtins=WORKFLOW_BUILTINS
    )
    if not validate_profile(profile, registry, HOSTED_DELIVERY).valid:
        raise Hold("invalid housekeeping profile")
    journal = installed_journal(
        installation,
        view.snapshot,
        authority.owner,
        ports,
        lambda: authority.require() == view.binding,
    )
    request = Request(
        installation,
        profile,
        view.life,
        view.raw,
        edge,
        authority.owner,
        identity,
        view.policy.source.digest,
        generation,
        digest((basis.proof_refs, retro.digest)),
        disposition,
        selected(profile, edge.source, edge.target),
        basis.proof,
        aggregate,
        retro,
    )
    return start(request, journal, ports, registry, recovery)


def stage(context, snapshot, life, raw, edge, *, outcome="open", preparing=False):
    from aitm_core.services import ServicePorts

    from .operations import Journal

    slots = selected(context.profile, edge.source, edge.target)
    if preparing:
        slots = tuple(entry for entry in slots if entry[0] == "onExit")
    if not slots:
        return None
    ports = context.housekeeping_ports or ServicePorts()
    journal = Journal(context.backend, snapshot, context.owner, context.transact)
    request = Request(
        context.housekeeping_installation,
        context.profile,
        life,
        raw,
        edge,
        context.owner,
        context.operation_id,
        context.policy_digest,
        context.owner.generation or 1,
        context.source.commit if context.source else sha256(raw).hexdigest(),
        outcome,
        slots,
    )
    return start(request, journal, ports, context.registry, outcome != "open")


def reopen(installation, view, operation, basis, ports):
    from aitm_core.ext.registry import load_extensions
    from aitm_core.machine.profile import load_profile
    from aitm_core.machine.slots import WORKFLOW_BUILTINS
    from aitm_core.recovery import RecoveryHold, _refused

    policy = view.checked.policy
    profile = load_profile(policy)
    edge = basis.edge
    receipt = basis.checkpoint.receipt
    stored = retained(installation.repository, view.snapshot, receipt)
    reverse = stored and any(
        r["decision"]["code"] == BLOCKED for r in stored["results"]
    )
    slots = selected(profile, edge.source, edge.target, reverse=reverse)
    if not slots:
        return view
    registry = load_extensions(
        policy, ports.extension_declarations, builtins=WORKFLOW_BUILTINS
    )
    journal = installed_journal(
        installation,
        view.snapshot,
        operation.owner,
        ports,
        lambda: installation.repository.tip() == journal.snapshot,
    )
    req = Request(
        installation,
        profile,
        view.state.domains["lifecycle"],
        view.raw,
        edge,
        operation.owner,
        operation.operation_id,
        policy.source.digest,
        receipt.generation,
        receipt.delivery_digest or receipt.retro_digest,
        "reopened",
        slots,
    )
    route = start(req, journal, ports, registry, True)
    decision = route.run()
    if decision.status == "blocked":
        raise _refused(decision.reason)
    if decision.status != "pass":
        raise RecoveryHold(decision.reason)
    route.seal()
    return replace(view, snapshot=journal.snapshot)
