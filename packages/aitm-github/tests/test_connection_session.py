from dataclasses import asdict
from types import SimpleNamespace as NS

import pytest
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.managed.lifecycle_runtime import HostedPhaseRequest
from aitm_core.providers.housekeeping import Hold
from test_configured import terminal

from aitm_github.adoption import authorized_session, runtime
from aitm_github.configured_close import Close
from aitm_github.connection_session import Session


def fixture(monkeypatch, mode="signoff"):
    scope, op, t = terminal()
    route = t.host.route
    anchor = op.installation()
    anchor.repository = NS(tip=lambda: NS(revision="tip"))
    anchor.code_remote = "origin"
    policy = NS(
        source=NS(digest=scope.policy),
        workflow=NS(digest=scope.workflow),
        revision="rev",
    )
    op.local = NS(resolve=lambda: (anchor, policy))
    op.route = route
    op.schedule = NS(parent=100, leaf=101, basis="tip")
    op.pin = "pin"
    get = op.get
    op.permit_phase = True

    def read(r):
        if r[0] == "phase":
            return op.permit_phase
        if r[0] == "native":
            return dict(accepted={"ledger": [1]}, observed={})
        if r[0] == "merge":
            return dict(merge="merge", review="xpr", ci="ci", result="4" * 40)
        return get(r)

    op.get = read
    lease = NS(
        identity="binding", generation=scope.generation, session="test", active=True
    )
    monkeypatch.setattr(
        "aitm_github.connection_session.Workspace", lambda _: NS(lookup=lambda _: lease)
    )
    action = dict(
        mode=mode,
        story=scope.story,
        binding="binding",
        generation=scope.generation,
        session="test",
        slots=[["onEnter", key] for key in CHECKS],
        scope=asdict(scope),
        issue="I",
        previous="d",
        terminal="z",
        review="accepted",
        base="1" * 40,
    )
    return Session(op, action), scope, op


def test_signoff_and_unmounted_refusal(monkeypatch):
    session, s, op = fixture(monkeypatch)
    req = HostedPhaseRequest("signoff", s.story, "binding", s.generation, "test")
    with pytest.raises(Hold):
        session.coordinator(req)
    with authorized_session(session):
        assert type(session.coordinator(req)) is Close
        with pytest.raises(Hold):
            session.phase(
                HostedPhaseRequest("test", s.story, "binding", s.generation, "test")
            )
        host = (
            runtime(session.anchor, session.policy)
            .resolve_hosted_phase(req)
            .ports.housekeeping
        )
        assert type(host.host) is Close
        native = host.host.native
        request = NS(
            life=NS(story_id=s.story),
            retro=NS(digest=s.evidence),
            policy=s.policy,
            generation=s.generation,
            slots=(),
            operation="signoff",
            outcome="delivered",
            reversal=False,
        )
        with pytest.raises(Hold):
            native.resolve(request)
        request.slots = tuple(("onEnter", key) for key in reversed(CHECKS))
        with pytest.raises(Hold):
            native.resolve(request)
        request.slots = tuple(("onEnter", key) for key in CHECKS)
        assert native.resolve(request) == s
        assert native.authenticate(native.read(request, "ledger"))
        op.ready = False
        with pytest.raises(Hold):
            host.finish(s, "signoff")
        assert len(op.writes) == 2
        op.ready = True
        assert host.finish(s, "signoff")
        assert len(op.writes) == 4
    with pytest.raises(Hold):
        host.finish(s, "signoff")


def test_merge_lease_and_revision(monkeypatch):
    from aitm_core.models.config import DeliveryTarget

    session, s, op = fixture(monkeypatch, "deliver")
    request = NS(
        binding="binding",
        generation=s.generation,
        session="test",
        planning="tip",
        operation_id="c" * 64,
        matches=lambda *args: True,
        inputs=NS(
            review=NS(story=s.story, review_id="accepted", reviewed=NS(head="2" * 40)),
            previous_target="1" * 40,
            target=DeliveryTarget(repository=s.repo, ref=op.d.code_ref),
        ),
    )
    with authorized_session(session):
        assert session.observe_ordinary_merge(request).observation.result == "4" * 40
        for key in ("generation", "planning", "binding"):
            altered = NS(**(vars(request) | {key: "wrong"}))
            with pytest.raises(Hold):
                session.observe_ordinary_merge(altered)
        request.inputs.review.review_id = "wrong"
        with pytest.raises(Hold):
            session.observe_ordinary_merge(request)
