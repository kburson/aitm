"""Session-bound installed GitHub bridge. No default credentials or automatic activation."""

from contextlib import contextmanager
from dataclasses import dataclass, replace

from aitm_core.housekeeping.hosted import HostedSource
from aitm_core.housekeeping.rules import identical
from aitm_core.providers.housekeeping import Hold, Target
from aitm_core.services import ServicePorts

from . import _session as _bound
from .live_housekeeping import list_project_fields
from .project24 import PROJECT, options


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
        # PR mutation and general managed operations remain outside this grant.
        return None

    def resolve_hosted_phase(self, request):
        from aitm_core.managed.lifecycle_runtime import HostedPhaseInvocation

        if (
            self.session is not current()
            or self.session.matches(self.installation, self.policy) is not True
        ):
            return None
        grant = self.session.phase(request)
        if grant is None:
            return None
        if request.operation not in ("dispose", "signoff", "evidence.reconcile"):
            return grant
        if self.session.handoff(request) is not True:
            raise Hold("housekeeping handoff required")
        host = self.session.coordinator(request)
        return HostedPhaseInvocation(grant.access, project_ports(host, grant.ports))


def project_ports(host, base: ServicePorts):
    source = HostedSource(host.resolve, host.read, host.authenticate)

    def basis(request):
        result = source.hosted_basis(request)
        scope = result.scope
        if (
            scope != host.scope
            or request.operation != host.operation
            or host.authorized(scope, request.operation) is not True
        ):
            raise Hold("unbound operator")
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
        housekeeping=Terminal(host.scope, host.operation, host),
    )


@dataclass(frozen=True)
class Terminal:
    requires_terminal = True
    scope: object
    operation: str
    host: object

    def require(self, scope, operation):
        if (
            scope != self.scope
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

    def pre_send(self, scope, delta):
        self.require(scope, self.operation)
        return self.host.pre_send(scope, delta)

    def prepare_send(self, scope, delta):
        self.require(scope, self.operation)
        return self.host.prepare_send(scope, delta)

    def apply(self, scope, delta, key):
        self.prepare_send(scope, delta)(key)

    def finish(self, scope, operation):
        self.require(scope, operation)

        def state():
            values = []
            for field in ("issue-closed", "board-terminal"):
                ob = self.observe(scope, Target(scope.repo, scope.story, field))
                if not ob.complete or not ob.version or type(ob.value) is not bool:
                    raise Hold("partial closure")
                values.append(ob.value)
            return values

        before = state()
        if self.host.confirmed(scope, operation) is not True:
            if any(before):
                raise Hold("unexpected early closure. Reconcile before signoff")
            # Coordinator owns durable intent, conditional sends and ambiguity probes.
            self.host.advance(scope, operation)
        if self.host.confirmed(scope, operation) is not True or not all(state()):
            raise Hold("unconfirmed closure or status")
        return True
