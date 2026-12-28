"""Session-bound installed GitHub bridge. No default credentials or automatic activation."""

from contextlib import contextmanager
from dataclasses import dataclass, replace

from aitm_core.housekeeping.hosted import HostedSource
from aitm_core.housekeeping.rules import identical
from aitm_core.providers.housekeeping import Hold, Target
from aitm_core.services import ServicePorts

from . import _session as _bound
from .configured_close import Close
from .live_housekeeping import list_project_fields


@contextmanager
def authorized_session(session):
    """Mount only for the lifetime of a verified coordinator invocation."""
    if session.authenticated() is not True:
        raise Hold("session unavailable")
    token = _bound.set(session)
    try:
        yield
    finally:
        _bound.reset(token)


def current():
    session = _bound.get()
    if session is None:
        from .host import current as disposable

        return disposable()
    if session.authenticated() is not True:
        raise Hold("expired host")
    return session


@dataclass(frozen=True)
class AuditHost:
    session: object

    def require(self):
        if _bound.get() is not self.session or self.session.authenticated() is not True:
            raise Hold("expired audit session")

    def housekeeping_audit(self, story):
        self.require()
        _, terminal = self.session.published(story)
        if terminal.scope.story != story:
            raise Hold("foreign audit scope")
        return terminal.scope, terminal

    def published_manifest(self, scope, operation):
        self.require()
        origin, terminal = self.session.published(scope.story)
        return (
            origin == operation == terminal.operation
            and terminal.scope == scope
            and self.session.verify_publication(scope, operation) is True
        )

    def housekeeping_operator(self, installation, revision, story):
        self.require()
        return self.session.housekeeping_operator(installation, revision, story)


def runtime(installation, policy):
    session = _bound.get()
    if (
        session is None
        or session.authenticated() is not True
        or session.matches(installation, policy) is not True
    ):
        return None
    return Runtime(session, installation, policy)


@dataclass(frozen=True)
class Runtime:
    session: object
    installation: object
    policy: object

    def resolve(self, operation, expected):
        from .ordered import project
        from .provision import Session
        from .retire import Session as RetirementSession

        if isinstance(self.session, (Session, RetirementSession)):
            if not self.session.matches(self.installation, self.policy):
                return None
            return self.session.resolve(operation, expected)
        if operation == "core.managed.pickup":
            from .pickup import project as pickup

            return pickup(self, expected)
        return project(self, operation, expected)

    def observe_ordinary_merge(self, request):
        """Delegate one complete, pinned read to the current authenticated session."""
        from aitm_core.delivery.remote import OrdinaryMergeReceipt, OrdinaryMergeRequest

        def active():
            return (
                _bound.get() is self.session
                and self.session.authenticated() is True
                and self.session.matches(self.installation, self.policy) is True
                and request.matches(self.installation, self.policy)
            )

        try:
            if type(request) is not OrdinaryMergeRequest or not active():
                return None
            pin = request.operation_id
            result = self.session.observe_ordinary_merge(request)
            if (
                type(result) is OrdinaryMergeReceipt
                and result.operation_id == pin == request.operation_id
                and active()
            ):
                return result
            return None
        except Exception:
            # No coordinator diagnostics or credentials cross the read boundary.
            return None

    def resolve_hosted_phase(self, request):
        if getattr(request, "operation", None) in (None, "delivery.observe"):
            return None
        from aitm_core.managed.lifecycle_runtime import HostedPhaseInvocation

        if (
            self.session is not current()
            or self.session.matches(self.installation, self.policy) is not True
        ):
            return None
        from .provision import Session
        from .retire import Session as RetirementSession

        if isinstance(self.session, (Session, RetirementSession)):
            return None
        grant = self.session.phase(request)
        if grant is None:
            return None
        if request.operation not in ("dispose", "signoff", "evidence.reconcile"):
            return grant
        if self.session.handoff(request) is not True:
            raise Hold("housekeeping handoff required")
        host = self.session.coordinator(request)

        def active():
            return (
                _bound.get() is self.session
                and self.session.authenticated() is True
                and self.session.matches(self.installation, self.policy) is True
                and self.session.handoff(request) is True
            )

        return HostedPhaseInvocation(
            grant.access, project_ports(host, grant.ports, active)
        )


def project_ports(host, base: ServicePorts, active):
    source = HostedSource(host.resolve, host.read, host.authenticate)

    def basis(request):
        if not active():
            raise Hold("expired housekeeping authority")
        result = source.hosted_basis(request)
        scope = result.scope
        if (
            scope != host.scope
            or request.operation != host.operation
            or host.authorized(scope, request.operation) is not True
        ):
            raise Hold("unbound operator")
        if type(host) is Close:
            host.validate(result)
            return result
        from .project24 import PROJECT, options

        if scope.project == PROJECT:
            if scope.repo != "kburson/aitm" or scope.story in range(1243, 1250):
                raise Hold("bootstrap or foreign repository")
            if "options" in result.accepted:
                rows = list_project_fields(host.get, "kburson", 24)
                approved = options(
                    scope.installation, rows, host.mapping, host.authenticate_mapping
                )
                if not identical(result.accepted["options"], approved):
                    raise Hold("unapproved mapping")
        elif host.isolated_pilot(scope) is not True:
            raise Hold("unknown project")
        return result

    return replace(
        base,
        housekeeping_basis=basis,
        housekeeping=Terminal(host.scope, host.operation, host, active),
    )


@dataclass(frozen=True)
class Terminal:
    requires_terminal = True
    scope: object
    operation: str
    host: object
    active: object

    def require(self, scope, operation):
        if (
            self.active() is not True
            or scope != self.scope
            or operation != self.operation
            or self.host.authorized(scope, operation) is not True
        ):
            raise Hold("missing current operator authorization")

    def observe(self, scope, target):
        self.require(scope, self.operation)
        return self.host.observe(scope, target)

    def drift_decisions(self, scope):
        self.require(scope, self.operation)
        return self.host.drift_decisions(scope)

    def require_pilot(self, scope):
        if type(self.host) is Close:
            self.require(scope, self.operation)
            return
        from .project24 import PROJECT

        if (
            scope.repo == "kburson/aitm"
            or scope.project == PROJECT
            or self.host.isolated_pilot(scope) is not True
        ):
            raise Hold("live cutover disabled")

    def pre_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        return self.host.pre_send(scope, delta)

    def prepare_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        send = self.host.prepare_send(scope, delta)
        if not callable(send):
            raise Hold("unsupported conditional operation")

        def guarded(key):
            self.require(scope, self.operation)
            self.require_pilot(scope)
            return send(key)

        return guarded

    def apply(self, scope, delta, key):
        self.prepare_send(scope, delta)(key)

    @property
    def signoff_batch(self):
        return self.host.batch if type(self.host) is Close else None

    def finish(self, scope, operation):
        self.require(scope, operation)
        if self.signoff_batch is not None:
            if self.signoff_batch.status != self.host.terminal:
                self.host._ready()
            return self.signoff_batch.finish()

        def state():
            values = []
            for field in ("issue-closed", "board-terminal"):
                ob = self.observe(scope, Target(scope.repo, scope.story, field))
                if not ob.complete or not ob.version or type(ob.value) is not bool:
                    raise Hold("partial closure")
                values.append(ob.value)
            return values

        before = state()
        confirmed = self.host.confirmed(scope, operation)
        if type(confirmed) is not bool:
            raise Hold("unknown closure receipt")
        if not confirmed:
            self.require_pilot(scope)
            self.require(scope, operation)
            pending = self.host.pending(scope, operation)
            if type(pending) is not bool:
                raise Hold("unknown pending receipt")
            if pending:
                if self.host.probe(scope, operation) is not True:
                    raise Hold("pending closure requires scoped repair and readback")
            elif any(before):
                raise Hold("unexpected early closure. Reconcile before signoff")
            else:
                try:
                    self.host.advance(scope, operation)
                except TimeoutError:
                    if self.host.probe(scope, operation) is not True:
                        raise Hold("ambiguous closure") from None
        if self.host.confirmed(scope, operation) is not True or not all(state()):
            raise Hold("unconfirmed closure or status")
        return True
