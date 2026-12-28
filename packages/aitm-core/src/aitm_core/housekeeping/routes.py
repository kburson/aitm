"""One route walk, separate from the fixed terminal event and operation schemas."""

import json
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256

from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.machine.housekeeping import CHECKS, READBACK
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import BlobWrite, story_event_path
from aitm_core.providers.housekeeping import Hold
from aitm_core.providers.local import LocalProjection

from .basis import Basis, local_basis
from .model import Facts
from .operations import Intent, digest, encode, reconcile, root
from .rules import evaluate, fields, targets

BLOCKED = "core.closeout.update-blocked"


def selected(profile, source, target):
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
    return slots


def manifest_path(story, operation):
    return f"{root(story)}/{digest(operation)}.json"


def verify_manifest(read, story, operation, pin, workflow, policy):
    raw = read(manifest_path(story, operation))
    if not raw or sha256(raw).hexdigest() != pin:
        raise Hold("missing or changed housekeeping manifest")
    record = json.loads(raw)
    scope = record["scope"]
    slots = record["slots"]
    if (
        not slots
        or len({tuple(slot) for slot in slots}) != len(slots)
        or any(
            phase not in ("onExit", "onEnter") or not key.startswith("core.closeout.")
            for phase, key in slots
        )
        or [phase for phase, _ in slots]
        != sorted((phase for phase, _ in slots), reverse=True)
    ):
        raise Hold("invalid retained slot order")
    if (
        (record["operation"], scope["story"], scope["workflow"], scope["policy"])
        != (operation, story, workflow, policy)
        or not record["results"]
        or [slot[1] for slot in record["slots"]]
        != [r["decision"]["code"] for r in record["results"]]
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
        if child not in graph.stories:
            raise Hold(f"historical child {child} lacks native terminal proof")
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
            if (
                record["scope"]["mode"] != "local"
                or receipt.operation != op
                or receipt.story != child
                or receipt.workflow != life.workflow_state
                or confirmed != required
            ):
                raise Hold(f"child {child} foreign or incomplete local terminal proof")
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
                        path = f"{root(target['story'])}/local/{digest((record['scope']['installation'], target['story'], field))}.json"
                        value = journal.read(path)
                        actual = (
                            json.loads(value)
                            if value
                            else ([] if field in ("blocked", "linked-pr") else None)
                        )
                        if actual != delta["desired"]:
                            raise Hold(
                                f"child {child} failed {result['decision']['code']} drifted {field}"
                            )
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
        self.refresh = None
        self.terminal_required = False
        self.batch = None
        self.manifest = None
        self.planned = {}

    def _plan(self, call, updated):
        """Check the entire proposed signoff before changing any project value."""
        i = self.intent
        names = fields(call.identifier, i.accepted, updated)
        observations = {}
        for target in targets(i.scope, i.accepted, names):
            current = self.ports.housekeeping.observe(i.scope, target)
            observations[target] = self.planned.get(target, current)
        result = evaluate(call, Facts(i.scope, i.accepted, observations, updated))
        for delta in result.proposals:
            if (
                delta.target.story != i.scope.story
                or delta.target.field not in self.batch.fields
            ):
                raise Hold("unsupported signoff change")
            observations[delta.target] = replace(delta.prior, value=delta.desired)
        if result.proposals:
            result = evaluate(call, Facts(i.scope, i.accepted, observations, updated))
        if result.decision.status == "pass":
            for delta in result.comparisons:
                if (
                    delta.target.field == CHECKS[call.identifier].target
                    and delta.target.field in self.batch.fields
                ):
                    self.planned[delta.target] = observations[delta.target]
            self.results.append(result)
        return result.decision

    def _apply_batch(self):
        i = self.intent
        self.batch.apply({t.field: ob.value for t, ob in self.planned.items()})
        # Re-evaluate every slot from real readback, never seal a projection.
        observations = {
            delta.target: self.ports.housekeeping.observe(i.scope, delta.target)
            for row in self.results
            for delta in row.comparisons
        }
        report = reconcile(replace(i, retained=observations), self.ports, preview=True)
        if not report.ok:
            raise Hold(report.results[-1].decision.reason or "signoff readback failed")
        self.results = list(report.results)

    def step(self, identifier, phase, *, projection=None):
        index = len(self.results)
        call = self.intent.calls[index]
        if (identifier, phase) != (call.identifier, call.phase):
            raise Hold("housekeeping traversal changed")
        updated = tuple(
            CHECKS[c.identifier].target
            for c in self.intent.calls[:index]
            if CHECKS[c.identifier].target
        )
        if self.batch is not None:
            return self._plan(call, updated)
        report = reconcile(
            replace(
                projection or self.intent, calls=(call,), updated=updated, offset=index
            ),
            self.ports,
        )
        result = report.results[0]
        if report.ok:
            self.results.append(result)
        return result.decision

    def run(self):
        self.results.clear()
        self.planned.clear()
        for call in self.intent.calls:
            decision = self.step(call.identifier, call.phase)
            if decision.status != "pass":
                return decision
        return GuardDecision("pass", "housekeeping-current")

    def seal(self, *, extra=()):
        i = self.intent
        if self.refresh and self.refresh() != Basis(i.scope, i.accepted):
            raise Hold("source evidence changed before commitment")
        if len(self.results) != len(i.calls):
            raise Hold("incomplete housekeeping traversal")
        if self.batch is not None:
            self._apply_batch()
        for result in self.results:
            for comparison in result.comparisons:
                if (
                    self.ports.housekeeping.observe(i.scope, comparison.target)
                    != comparison.prior
                ):
                    raise Hold(f"housekeeping drift: {comparison.target}")
        for comparison in extra:
            if (
                self.ports.housekeeping.observe(i.scope, comparison.target)
                != comparison.prior
            ):
                raise Hold("reversal drift")
        if self.terminal_required:
            finish = getattr(self.ports.housekeeping, "finish", None)
            if not callable(finish) or finish(i.scope, i.operation) is not True:
                raise Hold("guarded terminal closure unavailable")
            for result in self.results:
                for comparison in result.comparisons:
                    if (
                        self.ports.housekeeping.observe(i.scope, comparison.target)
                        != comparison.prior
                    ):
                        raise Hold(f"post-closure drift: {comparison.target}")
        record = dict(
            reversal=[asdict(d) for d in extra],
            slots=[(c.phase, c.identifier) for c in i.calls],
            operation=i.operation,
            scope=asdict(i.scope),
            results=[asdict(r) for r in self.results],
        )
        path = manifest_path(i.scope.story, i.operation)
        if self.batch is not None:
            record.update(
                changes=self.batch.audit,
                actor=i.journal.owner.actor.model_dump(mode="json"),
                at=datetime.now(UTC).isoformat(),
            )
            self.manifest = BlobWrite(path=path, content=encode(record))
            return digest(record)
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
    approval: object = None
    reversal: bool = False
    previous: object = None
    prior_scope: dict | None = None


def start(request, journal, ports, registry, restricted=False):
    if not request.slots and not request.reversal:
        return None
    if ports.housekeeping_basis is not None:
        basis = ports.housekeeping_basis(request)
        if request.installation:
            proof = request.proof
            revision = (
                proof.result.commit if proof and proof.result else request.revision
            )
            if (
                basis.scope.repo != request.installation.code_repository
                or basis.scope.kind != request.life.kind
                or basis.scope.revision != revision
                or not all(
                    (
                        basis.scope.project,
                        basis.scope.item,
                        basis.scope.graph,
                        basis.scope.cycle,
                        basis.scope.evidence,
                    )
                )
            ):
                raise Hold("foreign or stale housekeeping basis")
    elif request.installation and request.installation.issuer.backlog == "local":
        basis, observed = local_basis(request, journal)
        ports = replace(ports, housekeeping=LocalProjection(journal, observed))
    else:
        raise Hold("trusted housekeeping source unavailable")
    s = basis.scope
    if request.prior_scope and (s.cycle, s.cutoff) != (
        request.prior_scope["cycle"],
        request.prior_scope["cutoff"],
    ):
        raise Hold("prior cycle changed on reopen")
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
    route = Traversal(
        Basis(s, dict(basis.accepted)),
        calls,
        journal,
        request.operation,
        ports,
        registry,
        restricted,
    )
    if ports.housekeeping_basis:
        route.refresh = lambda: ports.housekeeping_basis(request)
    route.terminal_required = (
        s.mode == "hosted"
        and getattr(ports.housekeeping, "requires_terminal", False) is True
        and s.outcome not in ("open", "reopened")
        and not request.reversal
    )
    return route


def retained(repo, snapshot, receipt):
    """Verify both the original close commit and current immutable evidence."""
    from aitm_core.store.git_backend import _record_path

    if receipt.housekeeping is None:
        return None
    origin = repo.record_origin(snapshot, _record_path(receipt.operation))
    for current in (origin, snapshot):
        record = verify_manifest(
            lambda p: repo.read_blobs(current.tree, (p,))[p],
            receipt.story,
            receipt.operation,
            receipt.housekeeping,
            receipt.workflow.revision,
            receipt.policy,
        )
        if (
            record["scope"]["outcome"] != receipt.disposition
            or record["scope"]["generation"] != receipt.generation
        ):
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

    def approval():
        from aitm_core.signoff import _identity

        from .model import Observation

        if (
            authority.require() != view.binding
            or _identity(view, retro) != identity
            or (retro.story, retro.by.session) != (authority.story, authority.session)
        ):
            raise Hold("unbound signing request")
        s = route.intent.scope
        return Observation(
            ((authority.session, "approved", authority.story, s.cycle, s.revision),),
            identity,
        )

    route = start(
        replace(request, approval=approval), journal, ports, registry, recovery
    )
    if route and route.terminal_required and not recovery:
        route.batch = getattr(ports.housekeeping, "signoff_batch", None)
    return route


def stage(context, snapshot, life, raw, edge, *, outcome="open", preparing=False):
    from aitm_core.services import ServicePorts

    from .operations import Journal

    slots = selected(context.profile, edge.source, edge.target)
    if preparing:
        for phase, key in slots:
            if (
                context.registry.resolve(key, version=1, placement=phase).registration
                is None
            ):
                raise Hold(f"{key} registration unavailable")
        return None
    if (
        slots
        and outcome == "open"
        and edge.target == context.profile.lifecycle.terminal
    ):
        raise Hold("dedicated authorized closeout required")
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


def run_exit(route):
    """Reverse a recorded effect before readback, keeping prior evidence immutable."""
    from .operations import reverse_dependencies

    intent = route.intent
    rows = []
    if not intent.accepted.get("dependencies"):
        raise Hold("missing dependency graph for reopen")
    for n, declared, active, external in intent.accepted["dependencies"]:
        remaining = set(active)
        if intent.scope.story in declared:
            remaining.add(intent.scope.story)
        rows.append((n, declared, tuple(sorted(remaining)), external))
    projected = replace(
        intent, accepted={**intent.accepted, "dependencies": tuple(rows)}
    )
    restored = ()
    route.results.clear()
    for call in intent.calls:
        if call.identifier == READBACK:
            restored = reverse_dependencies(projected, route.ports.housekeeping)
            decision = route.step(call.identifier, call.phase, projection=projected)
        else:
            decision = route.step(call.identifier, call.phase)
        if decision.status != "pass":
            return decision, restored
    if not restored:
        restored = reverse_dependencies(projected, route.ports.housekeeping)
    return GuardDecision("pass", "housekeeping-current"), restored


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
    slots = selected(profile, edge.source, edge.target)
    reverse = bool(reverse and not any(key == BLOCKED for _, key in slots))
    if not slots and not reverse:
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

    exit_slots = tuple(pair for pair in slots if pair[0] == "onExit")
    entry_slots = tuple(pair for pair in slots if pair[0] == "onEnter")
    op = operation.operation_id
    prior = Request(
        installation,
        profile,
        view.state.domains["lifecycle"],
        view.raw,
        edge,
        operation.owner,
        op + "-exit",
        policy.source.digest,
        receipt.generation,
        stored["scope"]["revision"]
        if stored
        else receipt.delivery_digest or receipt.retro_digest,
        stored["scope"]["outcome"] if stored else receipt.disposition,
        exit_slots,
        reversal=reverse,
        previous=receipt,
        prior_scope=stored["scope"] if stored else None,
    )
    proposed = (
        view.raw.rstrip(b"\n")
        + b"\n"
        + b"".join(
            line.rstrip(b"\n") + b"\n" for line in operation.change.events[0].records
        )
    )
    next_request = replace(
        prior,
        raw=proposed,
        outcome="reopened",
        previous=None,
        prior_scope=None,
        operation=op,
        generation=receipt.generation + 1,
        revision=digest((op, receipt.retro_digest, profile.source.digest)),
        slots=entry_slots,
        reversal=False,
    )
    # Resolve both phases before taking the first claim.
    outgoing = start(prior, journal, ports, registry, True)
    incoming = start(next_request, journal, ports, registry, True)
    if incoming and stored and incoming.intent.scope.cycle == stored["scope"]["cycle"]:
        raise RecoveryHold("reopen entry must use the proposed cycle")
    for route in (outgoing, incoming):
        if not route:
            continue
        decision, restored = (
            run_exit(route) if route is outgoing and reverse else (route.run(), ())
        )
        if decision.status == "blocked":
            raise _refused(decision.reason)
        if decision.status != "pass":
            raise RecoveryHold(decision.reason)
        route.seal(extra=restored)
    return replace(view, snapshot=journal.snapshot)


def preview(context, call, raw):
    """Only use the pinned local tree. A match still needs live qualification."""
    from .operations import Journal
    from .rules import fields, targets

    installation = context.housekeeping_installation
    message = "live housekeeping verification required"
    if installation and installation.issuer.backlog == "local":
        try:
            journal = Journal(context.backend, call.snapshot, context.owner)
            request = Request(
                installation,
                context.profile,
                call.story,
                raw,
                call.edge,
                context.owner,
                context.operation_id,
                call.policy_digest,
                context.owner.generation or 1,
                sha256(raw).hexdigest(),
                "open",
                ((call.phase, call.identifier),),
            )
            basis, observed = local_basis(request, journal)
            provider = LocalProjection(journal, observed)
            names = fields(call.identifier, basis.accepted, ())
            retained = {
                t: provider.observe(basis.scope, t)
                for t in targets(basis.scope, basis.accepted, names)
            }
            intent = Intent(
                basis.scope,
                context.operation_id,
                (call,),
                basis.accepted,
                journal,
                retained=retained,
            )
            result = reconcile(
                intent, context.housekeeping_ports, preview=True
            ).results[0]
            if result.decision.reason:
                message += f". Retained comparison: {result.decision.reason}"
            if result.proposals:
                message += f". Proposed: {[(d.target.field, d.desired) for d in result.proposals]}"
        except (OSError, ValueError, KeyError, TypeError) as exc:
            message += f". Missing evidence: {exc}"
    return GuardDecision("unavailable", call.identifier, message)
