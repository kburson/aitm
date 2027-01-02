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
from aitm_github.signoff_batch import SignoffBatch


def fixture(monkeypatch, mode="signoff", parent=100):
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
    op.schedule = NS(parent=parent, leaf=101, basis="tip")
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
        identity="binding",
        generation=scope.generation,
        session="test",
        active=True,
        purpose="implementation",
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


@pytest.mark.parametrize("parent", [None, 100])
def test_signoff_and_unmounted_refusal(monkeypatch, parent):
    session, s, op = fixture(monkeypatch, parent=parent)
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
        receipt = native.read(request, "ledger")
        assert native.authenticate(receipt)
        with monkeypatch.context() as patch:
            patch.setattr(
                native,
                "facts",
                lambda: dict(accepted={"ledger": [2]}, observed={"ledger": [2]}),
            )
            assert not native.authenticate(receipt)
            target = NS(authority=s.repo, story=s.story, field="ledger")
            assert native.observe(s, target).value == (2,)
        op.ready = False
        with pytest.raises(Hold):
            host.finish(s, "signoff")
        assert len(op.writes) == 2
        op.ready = True
        assert host.finish(s, "signoff")
        assert len(op.writes) == 4
    with pytest.raises(Hold):
        host.finish(s, "signoff")


@pytest.mark.parametrize("parent", [None, 100])
def test_merge_lease_and_revision(monkeypatch, parent):
    from aitm_core.models.config import DeliveryTarget

    session, s, op = fixture(monkeypatch, "deliver", parent=parent)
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


def test_restart_after_second_field_and_completed_retry(tmp_path):
    s, project, port = terminal()
    sent = []
    pending = tmp_path / "pending.json"

    def write(*args):
        project.exchange(project.d.primary, *args)
        sent.append(args[1])
        if len(sent) == 2:
            raise TimeoutError

    targets = {"actual": 0.25, "actual-coverage": "Verified", "disposition": "del"}

    def attempt():
        b = SignoffBatch(port.host.board, s, "d", "z", pending, write)
        b.apply(targets)
        return b

    with pytest.raises(TimeoutError):
        attempt()
    assert len(sent) == 2 and pending.exists()
    recovered = attempt()
    assert len(sent) == 3
    assert recovered.audit["actual"]["before"] is None
    assert recovered.audit["actual-coverage"]["after"] == "Verified"
    recovered.finish()
    assert project.closed and len(sent) == 5
    attempt().finish()
    assert len(sent) == 5


def test_ignored_field_prevents_closure(tmp_path):
    s, project, port = terminal()
    batch = SignoffBatch(
        port.host.board, s, "d", "z", tmp_path / "pending.json", lambda *args: None
    )
    with pytest.raises(Hold):
        batch.apply({"actual": 1.0})
    assert not project.closed


def test_only_verified_terminal_values_complete_projection(tmp_path):
    from dataclasses import replace

    from aitm_core.housekeeping.audit import audit
    from aitm_core.services import ServicePorts

    s, project, port = terminal()
    sent = []

    def send(*args):
        sent.append(args)
        if len(sent) == 1:
            project.exchange(project.d.primary, *args)

    batch = SignoffBatch(port.host.board, s, "d", "z", tmp_path / "pending.json", send)
    port.host.native.drift_decisions = lambda scope: ()
    host = replace(port, host=replace(port.host, batch=batch))
    batch.apply({})
    project.ready = True
    with pytest.raises(Hold):
        host.finish(s, host.operation)
    assert project.closed and batch.status == "d"
    batch.send = lambda *args: project.exchange(project.d.primary, *args)
    assert host.finish(s, host.operation)
    assert audit(s, ServicePorts(housekeeping=host)).ok
    project.ready = False
    assert host.finish(s, host.operation)
    batch.published()
    assert not batch.pending.exists()


def test_batch_refuses_changed_policy_before_send(monkeypatch, tmp_path):
    session, _, op = fixture(monkeypatch)
    op.signoff = True
    op.schedule.effects = ()
    op.schedule.operation = op.route.operation
    monkeypatch.setattr(
        "aitm_github.connection_session.state_directory", lambda repo: tmp_path
    )
    mounted = Session(op, session.action)
    with authorized_session(mounted):
        assert mounted.close.batch is not None
        assert mounted.authenticated()
        op.local.resolve = lambda: (
            session.anchor,
            NS(**(vars(session.policy) | {"revision": "changed"})),
        )

        def request(*args, gate):
            gate()
            pytest.fail("sent after policy changed")

        op.local.primary = NS(request=request)
        with pytest.raises(Hold):
            mounted.close.batch.send("POST", "graphql", {})
        assert len(op.writes) == 2


@pytest.mark.parametrize("attempt", ["original", "replaced"])
@pytest.mark.parametrize("parent", [None, 100])
def test_candidate_uses_synced_binding_for_same_attempt(monkeypatch, parent, attempt):
    from aitm_github import connection_session as module

    session, scope, _ = fixture(monkeypatch, "promote", parent=parent)
    lease = session.lease
    lease.scope = module.StoryRef(story=scope.story)
    lease.attempt = "original"
    current = NS(**{**vars(lease), "attempt": attempt, "paths": ("synced",)})

    def reload(scope, identity, generation, session):
        assert (scope, identity, generation, session) == (
            lease.scope,
            lease.identity,
            lease.generation,
            lease.session,
        )
        return current

    monkeypatch.setattr(module, "Workspace", lambda _: NS(require=reload))
    session.repo.tip = lambda: NS(tree="tree")
    session.repo.read_blobs = lambda tree, paths: {paths[0]: b""}
    state = NS(domains={"lifecycle": NS(relationships=NS(children=[]))})
    monkeypatch.setattr(module, "fold", lambda *_: state)
    active = NS(binding=lease.identity, generation=lease.generation, started=lease)
    monkeypatch.setattr(module, "current_attempt", lambda _: active)
    run = NS(phase="finished", outcome="passed", proof=True, candidate="candidate")
    monkeypatch.setattr(module, "latest_managed_pre_push", lambda _: run)
    monkeypatch.setattr(module, "read_retained_capture", lambda *a, **kw: b"{}")
    monkeypatch.setattr(module, "CaptureManifest", NS(model_validate_json=lambda x: x))
    monkeypatch.setattr(module, "manifest_applicable", lambda a, b, p, m: b is current)
    local = session.candidate_ports().candidate_verification.local
    if attempt == "original":
        assert local(run).outcome == "passed"
    else:
        with pytest.raises(Hold):
            local(run)


@pytest.mark.parametrize("mode", ["test", "review.pass"])
def test_standalone_phase_arguments(monkeypatch, mode):
    session, scope, op = fixture(monkeypatch, mode, parent=None)
    before = list(op.writes)
    session.action.update(evidence="record", identities="actors")
    with authorized_session(session):
        args = session.arguments()
        assert args[0] == mode.split(".")[0] and str(scope.story) in args
    with pytest.raises(Hold):
        Session(op, session.action | {"story": 100})
    with pytest.raises(Hold):
        Session(op, session.action | {"session": "foreign"})
    assert op.writes == before


def test_branchless_delivery_arguments(monkeypatch):
    session, _, op = fixture(monkeypatch, "deliver", parent=None)
    session.lease.purpose = "deliverable"
    session.lease.branch = None
    before = list(op.writes)
    with pytest.raises(Hold):
        Session(op, session.action | {"session": "foreign"})
    with authorized_session(session):
        with pytest.raises(Hold):
            session.arguments()
        del session.action["base"]
        args = session.arguments()
        assert args[-4:] == ["--method", "archive", "--review", "accepted"]
        assert "--merge-base" not in args
        session.lease.branch = "refs/heads/main"
        with pytest.raises(Hold):
            session.arguments()
        session.lease.branch = None
        del session.action["review"]
        with pytest.raises(Hold):
            session.arguments()
    assert op.writes == before
