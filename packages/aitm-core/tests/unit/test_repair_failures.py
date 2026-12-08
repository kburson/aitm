"""Check forward-only planning repair with injected history and ref effects."""

from contextlib import nullcontext
from dataclasses import replace
from types import SimpleNamespace

import pytest

from aitm_core.models.common import LocalOutcome, PublicationOutcome, StoreAnchor
from aitm_core.store import repair
from aitm_core.store.backend import Snapshot
from aitm_core.store.fetch import Freshness
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.validation import ValidationReport


@pytest.fixture
def history():
    anchor = StoreAnchor(
        store_uuid="fixture",
        root_commit="1" * 40,
        code_default_ref="refs/heads/trunk",
        planning_ref="refs/heads/planning",
        planning_remote=None,
    )
    prefix = Snapshot(anchor.planning_ref, "2" * 40, "3" * 40)
    bad = Snapshot(anchor.planning_ref, "4" * 40, "5" * 40)
    restored = Snapshot(anchor.planning_ref, "6" * 40, "7" * 40)
    candidate = Snapshot(anchor.planning_ref, "8" * 40, restored.tree)
    plan = repair.RepairPlan(
        anchor, bad, prefix, bad.revision, ".aitm/repairs/repair.json", b"receipt"
    )
    return plan, restored, candidate


@pytest.mark.parametrize("reason", [None, "planning-history-must-be-linear"])
def test_plan_repair_requires_a_diagnosed_linear_invalid_suffix(
    history, reason, monkeypatch
):
    plan, _, _ = history
    report = ValidationReport(
        LocalOutcome.INTEGRITY_ERROR if reason else LocalOutcome.COMPLETED,
        plan.bad_tip.revision,
        reason,
        valid_prefix=plan.valid_prefix.revision if reason else None,
        first_invalid=plan.first_invalid if reason else None,
    )
    monkeypatch.setattr(repair, "validate_history", lambda *_, **__: report)
    with pytest.raises(
        ValidationRejected, match=reason or "exact tip has no eligible repair"
    ):
        repair.plan_repair(plan.anchor, plan.bad_tip.revision, repository=object())


@pytest.mark.parametrize(
    ("observed_tip", "policy_trusted", "error", "reason"),
    [
        ("bad", False, ValidationRejected, "trusted code policy is unavailable"),
        ("advanced", True, repair.RepairConflict, "local planning tip differs"),
        ("bad", True, None, None),
    ],
)
def test_local_repair_basis_requires_trusted_policy_and_expected_tip(
    history, observed_tip, policy_trusted, error, reason, monkeypatch
):
    plan, _, advanced = history
    observed = plan.bad_tip if observed_tip == "bad" else advanced
    repo = SimpleNamespace(tip=lambda: observed, _oid=lambda x: x)
    source = "9" * 40
    selected = SimpleNamespace(
        policy=SimpleNamespace(writes_fenced=not policy_trusted),
        reason=None,
        views=SimpleNamespace(
            code_freshness=Freshness.LOCAL_ONLY,
            local=SimpleNamespace(observed_commit=source),
        ),
    )
    installation = SimpleNamespace(
        repository=repo,
        store=plan.anchor,
        policy_ref=lambda _: plan.anchor.code_default_ref,
    )
    monkeypatch.setattr(repair, "preflight_policy", lambda _: selected)
    if error is None:
        assert repair._basis(installation, plan.bad_tip.revision) == (
            plan.anchor,
            source,
        )
    else:
        with pytest.raises(error, match=reason):
            repair._basis(installation, plan.bad_tip.revision)


@pytest.mark.parametrize(
    ("case", "local", "publication", "reason"),
    [
        (
            "changed plan",
            LocalOutcome.CONFLICT,
            PublicationOutcome.NOT_APPLICABLE,
            "repair proof changed",
        ),
        (
            "lost compare-and-swap",
            LocalOutcome.CONFLICT,
            PublicationOutcome.NOT_APPLICABLE,
            "local planning ref changed",
        ),
        (
            "invalid new commit",
            LocalOutcome.INTEGRITY_ERROR,
            PublicationOutcome.NOT_APPLICABLE,
            "tree write failed",
        ),
        (
            "local repair",
            LocalOutcome.COMPLETED,
            PublicationOutcome.NOT_APPLICABLE,
            None,
        ),
        (
            "lost remote acknowledgement",
            LocalOutcome.COMPLETED,
            PublicationOutcome.PENDING,
            None,
        ),
    ],
)
def test_apply_repair_preserves_result_of_the_local_commit_and_observes_remote_separately(
    history, case, local, publication, reason, monkeypatch
):
    plan, restored, candidate = history
    remote = case == "lost remote acknowledgement"
    repo = SimpleNamespace(ref=plan.anchor.planning_ref, tip=lambda: plan.bad_tip)
    installation = SimpleNamespace(repository=repo, store=plan.anchor)
    monkeypatch.setattr(repair, "_basis", lambda *_: (plan.anchor, "9" * 40))
    monkeypatch.setattr(
        repair,
        "plan_repair",
        lambda *_, **__: (
            replace(plan, receipt=b"different evidence")
            if case == "changed plan"
            else plan
        ),
    )
    checks = []

    def verify(before, after):
        assert before == plan.bad_tip and after == candidate
        checks.append("gate")

    verify.assert_excluded = lambda: checks.append("excluded")
    storage = SimpleNamespace(_gate=lambda *_: nullcontext(verify))
    monkeypatch.setattr(repair, "backend", lambda *_, **__: storage)

    def push(revision, expected):
        assert remote and (revision, expected) == (
            candidate.revision,
            plan.bad_tip.revision,
        )
        checks.append("push")
        raise OSError("acknowledgement lost")

    publisher = SimpleNamespace(remote="fixture-remote" if remote else None, _push=push)
    monkeypatch.setattr(repair, "Publisher", lambda _: publisher)

    def readback(_):
        assert remote
        checks.append("readback")
        raise OSError("readback unavailable")

    monkeypatch.setattr(repair, "preflight_policy", readback)
    repo.read_blobs = lambda _, paths: dict.fromkeys(paths)
    repo._run = lambda *_: SimpleNamespace(returncode=0)

    def create_commit(prefix, changes, identity):
        assert (prefix, changes, identity) == (
            plan.valid_prefix,
            {plan.receipt_path: plan.receipt},
            plan.operation_id,
        )
        if case == "invalid new commit":
            raise OSError("tree write failed")
        return restored

    def write_commit(tree, parent, message):
        assert tree == restored.tree and parent == plan.bad_tip.revision
        assert plan.operation_id in message
        return candidate.revision.encode()

    def cas(new, expected):
        assert (new, expected) == (candidate.revision, plan.bad_tip.revision)
        checks.append("cas")
        return case != "lost compare-and-swap"

    repo.create_commit = create_commit
    repo.write_commit_with_parent = write_commit
    repo.read_tree = lambda revision: (
        candidate if revision == candidate.revision else None
    )
    repo.compare_and_swap = cas
    result = repair.apply_repair(plan, plan.bad_tip.revision, installation=installation)
    assert (result.command.local, result.command.publication) == (local, publication)
    if reason is not None:
        assert reason in result.reason
        assert result.snapshot == plan.bad_tip
    else:
        assert result.snapshot == candidate
    if remote:
        assert checks == ["gate", "cas", "excluded", "push", "readback"]
    elif case in {"local repair", "lost compare-and-swap"}:
        assert checks == ["gate", "cas"]
    else:
        assert checks == []
