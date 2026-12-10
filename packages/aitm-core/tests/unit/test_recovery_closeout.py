"""Recovery observes real delivery and preserves independently authenticated closes."""

from types import SimpleNamespace

import pytest

from aitm_core.delivery.proofs import DeliveryReview
from aitm_core.models.source_review import CodeReviewSource
from tests.unit.test_recovery_terminal import terminal_writer as terminal_writer


def ordinary_review(**extra):
    return DeliveryReview(
        story=16,
        attempt="old-attempt",
        generation=3,
        review_id="review",
        activation_event="actual-activation",
        capsule_digest="a" * 64,
        policy_digest="b" * 64,
        activation_capture="c" * 64,
        reviewed=CodeReviewSource(
            kind="code",
            repository="repository",
            scope="refs/heads/trunk",
            base="a" * 40,
            head="b" * 40,
            tree="c" * 40,
            input_manifest="d" * 64,
        ),
        proof_refs=("manifest",),
        **extra,
    )


def test_recovery_delivery_wire_is_additive_and_keeps_original_activation():
    from aitm_core.delivery.proofs import RecoveryDeliveryReference

    assert "recovery" not in ordinary_review().model_dump()
    reference = RecoveryDeliveryReference(
        authority_id="authority",
        close_event="old-close",
        reopen_event="reopen",
        holder_event="holder",
        binding="binding",
        disposition_event="projection",
        mode="restored",
    )
    review = ordinary_review(recovery=reference)
    assert DeliveryReview.model_validate_json(review.model_dump_json()) == review
    assert review.activation_event != reference.disposition_event


@pytest.mark.parametrize(
    ("mode", "clock", "allowed"),
    [
        ("activated", "review-stopped", True),
        ("restored", "terminal-closed", True),
        ("activated", "terminal-closed", False),
        ("restored", "review-stopped", False),
        ("restored", "active", False),
    ],
)
def test_recovery_close_clock_requires_the_proven_mode(mode, clock, allowed):
    from aitm_core.delivery.recovery import recovery_clock_eligible

    assert recovery_clock_eligible(mode, clock) is allowed


def test_frozen_closeout_reader_rejects_an_invalid_exclusive_cutoff():
    from aitm_core.delivery.recovery import (
        RecoveryCloseoutHold,
        read_recovery_closeouts,
    )

    result = read_recovery_closeouts(
        object(),
        snapshot=object(),
        state=SimpleNamespace(next_sequence=7),
        subject=object(),
        before_sequence=8,
    )
    assert result == RecoveryCloseoutHold("proof-conflict")


@pytest.mark.parametrize("change", [None, "holder", "refs", "authored", "proof"])
def test_recovery_close_final_authorizer_refuses_changed_inputs(monkeypatch, change):
    from aitm_core.delivery import recovery
    from aitm_core.models.operations import AuthorityOrigin
    from aitm_core.store import workspace

    original = SimpleNamespace(
        authority=object(),
        binding=object(),
        checked=object(),
        snapshot=object(),
        recovery="qualified",
        reads=("read",),
        repo=SimpleNamespace(root=object()),
    )
    retro = SimpleNamespace(path="retrospective", content=b"exact authored text")
    basis = object()
    current = SimpleNamespace(
        recovery="other" if change == "holder" else original.recovery,
        reads=("different",) if change == "refs" else original.reads,
    )
    monkeypatch.setattr(recovery, "load_recovery_view", lambda *_a, **_kw: current)
    monkeypatch.setattr(
        workspace,
        "read_stable_workspace",
        lambda *_: (b"changed" if change == "authored" else retro.content, False),
    )
    monkeypatch.setattr(
        recovery,
        "inspect_recovery_close_evidence",
        lambda _: object() if change == "proof" else basis,
    )
    result = recovery.authorize_recovery_close(original, retro, basis)
    assert result.origin == AuthorityOrigin.REGISTERED
    assert result.allowed == (change is None)
    assert result.reason == (None if change is None else "live-authority-refused")


@pytest.mark.parametrize(
    ("commit", "config", "moved", "accepted"),
    [
        ("new-integration", b"same", False, True),
        ("new-integration", b"changed", False, False),
        ("new-integration", b"same", True, False),
        ("stale-policy", b"same", False, False),
    ],
)
def test_recovery_policy_fence_compares_regular_bytes_across_integration(
    monkeypatch,
    commit,
    config,
    moved,
    accepted,
):
    from aitm_core.config import CommittedFile
    from aitm_core.delivery import recovery

    original = SimpleNamespace(
        source=CommittedFile(".aitm.toml", b"same"),
        workflow=CommittedFile(".aitm/workflow", b"workflow"),
    )
    monkeypatch.setattr(recovery, "_original_policy", lambda *_: original)
    monkeypatch.setattr(
        recovery,
        "_regular",
        lambda _repo, _tree, path: config if path == ".aitm.toml" else b"workflow",
    )
    refs = iter(("new-integration", "other" if moved else "new-integration"))
    repo = SimpleNamespace(
        require_direct_ref=lambda _ref: next(refs),
        read_tree=lambda _commit: SimpleNamespace(tree="tree"),
    )
    installed = SimpleNamespace(
        repository=repo, store=SimpleNamespace(code_default_ref="refs/heads/trunk")
    )
    policy = SimpleNamespace(
        revision=commit, tree="tree", source=original.source, workflow=original.workflow
    )
    if accepted:
        recovery._policy_current(installed, policy, object())
    else:
        with pytest.raises(
            recovery.RecoveryCloseoutHold, match="live-authority-refused"
        ):
            recovery._policy_current(installed, policy, object())


@pytest.mark.parametrize("advanced", [False, True])
def test_verified_recovery_close_refuses_a_live_target_move(monkeypatch, advanced):
    from aitm_core.delivery import recovery

    proof = SimpleNamespace(
        review="review",
        result=SimpleNamespace(commit="delivered"),
        target=SimpleNamespace(ref="refs/heads/target"),
    )
    observed = SimpleNamespace(
        proof=proof, event=SimpleNamespace(id="observation"), reads=()
    )
    expected = SimpleNamespace(id="projection")
    mode = SimpleNamespace(subject=object(), disposition=expected, reads=())
    view = SimpleNamespace(
        state=object(),
        installation=object(),
        snapshot=object(),
        binding=SimpleNamespace(attempt="attempt"),
        recovery=mode,
        story=1,
        raw=b"story journal",
        repo=SimpleNamespace(
            require_direct_ref=lambda _ref: "new" if advanced else "delivered",
            is_ancestor=lambda first, second: (first, second) == ("delivered", "new"),
        ),
    )
    monkeypatch.setattr(recovery, "_facts", lambda *_: ("event",))
    monkeypatch.setattr(recovery, "_historical_delivery", lambda *_: observed)
    monkeypatch.setattr(recovery, "_delivery_review", lambda _: "review")
    monkeypatch.setattr(recovery, "_inputs", lambda _: object())
    monkeypatch.setattr(recovery, "observe_delivery", lambda *_: observed)
    if advanced:
        with pytest.raises(
            recovery.RecoveryCloseoutHold, match="local-delivery-result-advanced"
        ):
            recovery.inspect_recovery_close_evidence(view)
    else:
        basis = recovery.inspect_recovery_close_evidence(view)
        assert basis.proof is proof and basis.proof_refs == (
            "recovery-review:projection",
            "recovery-delivery:observation",
        )


@pytest.mark.parametrize("route", ["observe", "signoff"])
@pytest.mark.parametrize("purpose", ["evidence", "implementation"])
def test_installed_recovery_dispatch_is_scoped_to_evidence_purpose(
    monkeypatch, route, purpose
):
    from contextlib import nullcontext

    from aitm_core import signoff
    from aitm_core.delivery import record, recovery
    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.reviews.source_record import SourceReviewRefusal

    binding = SimpleNamespace(purpose=BindingPurpose(purpose))
    authority = SimpleNamespace(
        story=1,
        session="session",
        workspace=SimpleNamespace(lock=nullcontext),
        require=lambda: binding,
    )
    retro = SimpleNamespace(story=1, by=SimpleNamespace(session="session"))
    result = object()

    def held(*_, **__):
        raise SourceReviewRefusal("ordinary authority unavailable")

    if route == "observe":
        owner = record
        monkeypatch.setattr(recovery, "record_recovery_delivery", lambda *_: result)

        def invoke():
            return record.record_delivery(authority, "review", "base", "fast-forward")
    else:
        owner = signoff
        monkeypatch.setattr(recovery, "sign_recovery", lambda *_: result)

        def invoke():
            return signoff.signoff(authority, retro)

    monkeypatch.setattr(owner, "_load", held)
    if purpose == "evidence":
        assert invoke() is result
    else:
        with pytest.raises(SourceReviewRefusal, match="ordinary authority unavailable"):
            invoke()


@pytest.mark.parametrize(
    ("mode", "failure"),
    [
        ("activated", None),
        ("restored", None),
        ("restored", "authorizer"),
        ("restored", "read-race"),
        ("restored", "unverified"),
        ("restored", "remaining-relation"),
    ],
)
def test_recovery_signoff_builds_one_scoped_batch(
    terminal_writer, monkeypatch, mode, failure
):

    from hashlib import sha256

    from aitm_core import signoff
    from aitm_core.delivery import recovery
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.models.operations import (
        AuthorityOrigin,
        EventAppend,
        ReadExpectation,
        WriteAuthorization,
        story_event_path,
    )
    from aitm_core.rules.trips import _stop_rows
    from aitm_core.store.backend import OperationResult
    from aitm_core.store.memory_backend import MemoryBackend

    ordinary, retro, _pin, _ = terminal_writer
    retro = retro.model_copy(update={"advisory_unverified": failure == "unverified"})
    link = recovery.RecoveryDeliveryReference(
        authority_id="authority",
        close_event="close",
        reopen_event="open",
        holder_event="holder",
        binding="binding",
        disposition_event="disposition",
        mode=mode,
    )
    ordinary.attempt.clock_mode = (
        "terminal-closed" if mode == "restored" else "review-stopped"
    )
    ordinary.attempt.used_millis = 5
    ordinary.authority.workspace.repo = ordinary.repo
    proof_path = ".aitm/stories/000/1/evidence/registered-recovery-proof.json"
    evidence = signoff.CloseEvidence(
        proof=SimpleNamespace(
            digest="d" * 64,
            review=SimpleNamespace(recovery=link),
        ),
        reads=(
            ReadExpectation(path=proof_path, digest=sha256(b"approved").hexdigest()),
        ),
    )
    view = recovery.RecoveryDeliveryView(
        ordinary.authority,
        ordinary.policy,
        ordinary.snapshot,
        ordinary.binding,
        ordinary.state,
        ordinary.life,
        ordinary.attempt,
        object(),
        ordinary.raw,
        {},
        None,
        object(),
        object(),
        SimpleNamespace(mode=mode),
        (),
    )
    monkeypatch.setattr(signoff, "inspect_close_evidence", lambda _: evidence)
    monkeypatch.setattr(
        signoff,
        "load_extensions",
        lambda *_a, **_kw: SimpleNamespace(
            resolve=lambda *_a, **_kw: SimpleNamespace(registration=object()),
        ),
    )
    monkeypatch.setattr(signoff, "_stop_rows", _stop_rows)
    if failure == "remaining-relation":
        monkeypatch.setattr(signoff, "_related", lambda *_: (2, (), ()))
    permitted = failure != "authorizer"
    monkeypatch.setattr(
        recovery,
        "authorize_recovery_close",
        lambda *_: WriteAuthorization(
            allowed=permitted,
            origin=AuthorityOrigin.REGISTERED,
            reason=None if permitted else "live-authority-refused",
        ),
    )
    rows = []

    def append(context, state, raw, proposed, **kwargs):
        rows.extend(proposed)
        return EventAppend(story=1, records=(b"terminal",))

    def mutate(_installation, operation, snapshot, *, ports):
        if failure == "read-race":
            journal = story_event_path(ordinary.story)
            backend = MemoryBackend({journal: ordinary.raw, proof_path: b"substituted"})
            initial = backend.snapshot()
            denied = backend.transact(operation, initial)
            assert not denied.command.local == LocalOutcome.COMPLETED
            assert denied.authorization is None and backend.snapshot() == initial
            assert backend.read(
                initial, (retro.path, signoff._close_path(1, "close"), journal)
            ) == {
                retro.path: None,
                signoff._close_path(1, "close"): None,
                journal: ordinary.raw,
            }
            return denied
        authorization = ports.write_authorization(operation.owner, operation.change)
        assert authorization.allowed == permitted
        assert (
            signoff.CloseReceipt.model_validate_json(
                operation.intent.payload
            ).recovery_delivery
            == link
        )
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=LocalOutcome.COMPLETED if permitted else LocalOutcome.REFUSED,
            ),
            snapshot,
            authorization.reason,
        )

    monkeypatch.setattr(signoff, "_append", append)
    monkeypatch.setattr(signoff, "mutate", mutate)
    if failure in {"unverified", "remaining-relation"}:
        with pytest.raises(signoff.SignoffRefused):
            signoff._sign(view, retro, "close")
        assert not rows
    else:
        result, retryable = signoff._sign(view, retro, "close")
        assert not retryable
        if failure == "read-race":
            assert result.command.local == LocalOutcome.CONFLICT
            assert result.command.evidence == ("read-set-changed",)
            return
        assert result.command.local == (
            LocalOutcome.COMPLETED if permitted else LocalOutcome.REFUSED
        )
        assert (result.command.evidence == ("live-authority-refused",)) is (
            not permitted
        )
        assert sum(name == "core.attempt.clock.changed" for name, _, _ in rows) == int(
            mode == "activated"
        )
        assert sum(name == "core.session.ended" for name, _, _ in rows) == 1
