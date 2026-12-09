"""Recovery proof uses the retained work and consumes one exact holder spend."""

import pytest

from aitm_core.execution.admission import ExecutionRequest
from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.verification import MANAGED_EXECUTOR, CaptureManifest
from aitm_core.reducers.attempts import AttemptIntegrityError, _record_execution

BASE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
WORK = SourceSnapshot(commit="c" * 40, tree="d" * 40)


def request(**extra):
    return ExecutionRequest(
        story=1,
        attempt="attempt",
        generation=3,
        binding="holder",
        session="agent",
        request_id="request",
        action_key="core.verify.local-pre-push",
        executor=MANAGED_EXECUTOR,
        candidate=ExecutionCandidate(source=WORK),
        **extra,
    )


def test_ordinary_request_omits_recovery_authority_and_recovery_round_trips():
    assert "recovery_authority_id" not in request().model_dump()
    recovery = request(recovery_authority_id="authority")
    assert ExecutionRequest.model_validate_json(recovery.model_dump_json()) == recovery


def test_recovery_manifest_declares_exact_branchless_tracked_capture():
    from aitm_core.models.verification import RecoveryCapture

    pin = RecoveryCapture(
        authority="authority",
        holder_event="holder",
        work_ref="refs/heads/author",
        plan_digest="4" * 64,
    )
    manifest = CaptureManifest(
        authority_store="store",
        story=1,
        attempt="attempt",
        binding="holder",
        generation=3,
        branch=None,
        source=WORK,
        policy=BASE,
        policy_digest="5" * 64,
        declarations=(),
        output_roots=(),
        entries=(),
        recovery=pin,
    )
    assert CaptureManifest.model_validate_json(manifest.content) == manifest
    for switched in (
        dict(branch="refs/heads/author"),
        dict(declarations=("checker.py",)),
    ):
        with pytest.raises(ValueError):
            CaptureManifest.model_validate(manifest.model_dump() | switched)


@pytest.mark.parametrize(
    ("origin", "action", "executor", "ident", "valid"),
    [
        (False, "managed-verification", "legacy", "authority", True),
        (False, "managed-verification", "legacy", None, False),
        (False, "managed-verification", "legacy", "other", False),
        (False, "core.verify.local-pre-push", MANAGED_EXECUTOR, "authority", False),
        (True, "managed-verification", MANAGED_EXECUTOR, "authority", False),
        (True, "core.verify.local-pre-push", "other", "authority", False),
        (True, "core.verify.local-pre-push", MANAGED_EXECUTOR, "authority", True),
        (None, "core.verify.local-pre-push", MANAGED_EXECUTOR, "authority", False),
    ],
)
def test_c55_separates_legacy_from_exact_origin_bearing_action(
    origin, action, executor, ident, valid
):
    from types import SimpleNamespace as NS

    from aitm_core.models.attempts import ExecutionRecorded

    authority = NS(
        authority_id="authority",
        allowed=("managed-verification",),
        origin=NS(work=WORK) if origin else None,
    )
    base = NS(
        executions={},
        generation=3,
        binding="holder",
        closed=False,
        clock_mode="active",
        source=BASE,
        recovery_generations={3: authority} if origin is not None else {},
        evidence_generations=(NS(generation=3, binding="holder"),) if origin else (),
        recovery_bound=True,
        recovery=authority if origin is not None else None,
        model_copy=lambda *, update: update,
    )
    fact = ExecutionRecorded(
        attempt="attempt",
        generation=3,
        execution_id="exec",
        request_id="request",
        action_key=action,
        executor=executor,
        authority_store="store",
        authority_ref="refs/heads/planning",
        expected_prior_version="a" * 40,
        source=BASE,
        phase="prepared",
        candidate=ExecutionCandidate(source=WORK, capture_manifest="6" * 64),
        recovery_authority_id=ident,
    )
    if valid:
        assert _record_execution(base, fact)["executions"]["exec"] == (fact,)
    else:
        with pytest.raises(AttemptIntegrityError):
            _record_execution(base, fact)


@pytest.mark.parametrize(
    "result", ["diagnostic-passed", "failed", "publication-pending"]
)
def test_nonauthoritative_process_result_cannot_start_marker_production(result):
    from types import SimpleNamespace as NS

    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.verification.recovery import record_recovery_effect

    command = CommandResult(
        operation_id="run",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING
        if result == "publication-pending"
        else PublicationOutcome.NOT_APPLICABLE,
    )
    service = NS(
        _published=lambda item: item.publication == PublicationOutcome.NOT_APPLICABLE
    )
    process = NS(
        command=command,
        effective=result != "diagnostic-passed",
        observed=NS(
            phase="finished", outcome="failed" if result == "failed" else "passed"
        ),
    )
    assert record_recovery_effect(service, object(), process) is None


def test_recovery_spend_identity_excludes_adjacent_capture_and_preserves_holder_scope():
    from dataclasses import replace
    from types import SimpleNamespace as NS

    from aitm_core.verification.recovery import RecoveryVerificationSubject, _request_id

    class Plan:
        def model_dump(self, *, mode):
            return {"digest": "7" * 64, "generation": 1}

    pin = NS(
        authority_store="store",
        authority_ref="refs/heads/planning",
        work=WORK,
        plan=Plan(),
    )
    subject = RecoveryVerificationSubject(
        1, "authority", "close", "reopen", "holder", 3, "binding", pin
    )
    spend = _request_id(subject, "attempt", "agent", "policy", "workflow")
    assert spend == _request_id(subject, "attempt", "agent", "policy", "workflow")
    assert spend != _request_id(
        replace(subject, generation=4), "attempt", "agent", "policy", "workflow"
    )
    assert spend != _request_id(subject, "attempt", "different", "policy", "workflow")
    assert (
        request().model_copy(update={"request_id": spend}).execution_id
        == request(
            recovery_authority_id="authority",
        )
        .model_copy(
            update={
                "request_id": spend,
                "candidate": ExecutionCandidate(source=WORK, capture_manifest="9" * 64),
            }
        )
        .execution_id
    )


@pytest.mark.parametrize(
    "phase", ["started", "cancel-requested", "uncertain", "finished"]
)
def test_spent_run_does_not_reopen_the_executor_on_retry(phase):
    from types import SimpleNamespace as NS

    from aitm_core.verification.recovery import recovery_launch_spent

    other = NS(
        execution_id="another",
        generation=3,
        recovery_authority_id="different",
        phase=phase,
    )
    current = request(recovery_authority_id="authority")
    before = NS(
        execution_id=current.execution_id,
        generation=3,
        recovery_authority_id="authority",
        phase="admitted",
    )
    latest = NS(
        execution_id=current.execution_id,
        generation=3,
        recovery_authority_id="authority",
        phase=phase,
    )
    assert not recovery_launch_spent(
        current, NS(executions={"other": (other,), current.execution_id: (before,)})
    )
    assert recovery_launch_spent(
        current, NS(executions={current.execution_id: (before, latest)})
    )


@pytest.mark.parametrize(
    ("purpose", "shared", "offline", "fresh", "prepared", "outcome"),
    [
        ("evidence", False, True, True, True, "completed"),
        ("evidence", False, True, True, False, "unavailable"),
        ("evidence", True, True, True, True, "unavailable"),
        ("evidence", True, False, False, True, "unavailable"),
        ("evidence", True, False, True, True, "completed"),
        ("implementation", True, False, True, True, "completed"),
    ],
)
def test_installed_prepare_only_refreshes_online_shared_recovery(
    monkeypatch,
    purpose,
    shared,
    offline,
    fresh,
    prepared,
    outcome,
):
    from contextlib import nullcontext
    from types import SimpleNamespace as NS

    from aitm_core.cli import test_prepare
    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.models.common import LocalOutcome

    install = NS(store=NS(planning_remote="fixture" if shared else None))
    binding = NS(purpose=BindingPurpose(purpose))
    capture = NS(directory="sealed")
    cached = NS(outcome=LocalOutcome.COMPLETED, policy="cached")
    current = NS(
        outcome=LocalOutcome.COMPLETED if fresh else LocalOutcome.UNAVAILABLE,
        policy="fresh" if fresh else None,
    )
    holder = NS(lock=nullcontext, require=lambda *_: binding)
    calls = []

    def policy(anchor, *, cached=False):
        assert anchor is install
        calls.append(("inspect", cached))
        return initial if cached else current

    initial = cached

    def capture_exact(anchor, lease, policy, **options):
        assert (anchor, lease) == (install, binding)
        calls.append(("capture", policy, options.get("checked")))
        return capture

    def provision(anchor, lease, policy, pinned_inputs, *, offline):
        assert (anchor, lease, pinned_inputs) == (install, binding, capture)
        calls.append(("provision", policy, offline))
        ready = NS(
            directory="/exact/environment",
            receipt=NS(identity=NS(digest="environment"), inventory_digest="inventory"),
        )
        return NS(
            status="ready" if prepared else "missing",
            prepared=ready if prepared else None,
            reason="cold installer cache",
        )

    monkeypatch.setattr(test_prepare, "Repository", lambda *_: object())
    monkeypatch.setattr(test_prepare, "_active_installation", lambda _: (install, None))
    monkeypatch.setattr(test_prepare, "Workspace", lambda _: holder)
    monkeypatch.setattr(test_prepare, "preflight_policy", policy)
    monkeypatch.setattr(test_prepare, "capture_inputs", capture_exact)
    monkeypatch.setattr(test_prepare, "provision", provision)
    monkeypatch.setattr(
        test_prepare, "_discard", lambda path: calls.append(("discard", path))
    )
    args = ("1", "--binding", "proof", "--generation", "3", "--session", "holder")
    command = test_prepare.handle(
        ("test", "prepare"), (*args, "--offline") if offline else args
    )

    assert command.local.value == outcome
    needs_fresh = shared and purpose == "evidence"
    assert calls[0] == ("inspect", True)
    if needs_fresh and offline:
        assert len(calls) == 1 and "fresh publication" in command.evidence[0]
    elif needs_fresh and not fresh:
        assert calls == [("inspect", True), ("inspect", False)]
    else:
        policy_name = "fresh" if needs_fresh else "cached"
        authority = (
            (current if needs_fresh else cached) if purpose == "evidence" else None
        )
        assert calls[-3:] == [
            ("capture", policy_name, authority),
            ("provision", policy_name, offline),
            ("discard", "sealed"),
        ]
        if prepared:
            assert '"environment": "/exact/environment"' in command.evidence[0]
        else:
            assert "cold installer cache" in command.evidence[0]


def test_recovery_prepare_rejects_wrong_private_holder_before_provision(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace as NS

    from aitm_core.cli import test_prepare
    from aitm_core.models.common import LocalOutcome
    from aitm_core.store.workspace import BindingConflict

    def wrong(*_):
        raise BindingConflict("foreign holder")

    monkeypatch.setattr(test_prepare, "Repository", lambda *_: None)
    monkeypatch.setattr(
        test_prepare, "_active_installation", lambda _: (object(), None)
    )
    monkeypatch.setattr(
        test_prepare, "Workspace", lambda _: NS(lock=nullcontext, require=wrong)
    )
    monkeypatch.setattr(
        test_prepare,
        "preflight_policy",
        lambda *_, **__: NS(outcome=LocalOutcome.COMPLETED, policy=object()),
    )
    result = test_prepare.handle(
        ("test", "prepare"),
        ("1", "--binding", "foreign", "--generation", "3", "--session", "holder"),
    )
    assert result.local == LocalOutcome.REFUSED and result.evidence == (
        "foreign holder",
    )


@pytest.mark.parametrize("mode", [b"100755", b"120000"])
def test_recovery_capture_reads_exact_committed_blob_and_refuses_symlink(
    monkeypatch, tmp_path, mode
):
    from contextlib import nullcontext
    from types import SimpleNamespace as NS

    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.models.binding import StoryRef
    from aitm_core.models.verification import RecoveryCapture
    from aitm_core.verification import capture

    holder = NS(work_pin=NS(work=WORK))
    recovery = RecoveryCapture(
        authority="authority",
        holder_event="holder",
        work_ref="refs/heads/author",
        plan_digest="4" * 64,
    )
    policy = NS(
        config=NS(test=NS(inputs=())),
        revision=BASE.commit,
        tree=BASE.tree,
        source=NS(digest="5" * 64),
    )
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (checkout / "checker").write_bytes(b"wrong checkout bytes")
    repo_calls = []

    def listed(pinned, *, full_tree):
        assert pinned == WORK.tree and not full_tree
        return mode + b" blob " + b"e" * 40 + b"\tchecker\0"

    def read(pinned, names):
        assert pinned == WORK.tree and names == ("checker",)
        repo_calls.append(names)
        return {"checker": b"exact committed bytes"}

    repo = NS(tip=lambda: "planning", read_tree_entries=listed, read_blobs=read)
    install = NS(repository=repo, store=NS(store_uuid="store"))
    binding = NS(
        purpose=BindingPurpose.EVIDENCE,
        scope=StoryRef(story=1),
        attempt="attempt",
        identity="binding",
        generation=3,
        branch=None,
        source=BASE,
        worktree=str(checkout),
    )
    checked = NS(policy=policy)
    monkeypatch.setattr(capture, "Workspace", lambda _: NS(lock=nullcontext))
    monkeypatch.setattr(capture, "_outside_worktrees", lambda *_: None)
    monkeypatch.setattr(capture, "require_recovery_holder", lambda *_: holder)
    monkeypatch.setattr(capture, "capture_pin", lambda *_: recovery)
    monkeypatch.setattr(capture, "recovery_material", lambda *_: (WORK, recovery))

    with pytest.raises(
        capture.CaptureUnavailable, match="requires exact published authority"
    ):
        capture.capture_inputs(install, binding, policy, parent=tmp_path)
    if mode == b"120000":
        with pytest.raises(capture.CaptureUnavailable, match="regular tracked"):
            capture.capture_inputs(
                install, binding, policy, parent=tmp_path, checked=checked
            )
        assert not repo_calls
    else:
        sealed = capture.capture_inputs(
            install, binding, policy, parent=tmp_path, checked=checked
        )
        try:
            assert (
                sealed.source_directory / "checker"
            ).read_bytes() == b"exact committed bytes"
            assert (
                sealed.manifest.source == WORK and sealed.manifest.entries[0].executable
            )
            assert sealed.manifest.recovery == recovery and repo_calls == [("checker",)]
        finally:
            capture._discard(sealed.directory)
