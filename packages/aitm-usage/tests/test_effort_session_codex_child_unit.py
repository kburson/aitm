import hashlib
import json
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from test_effort_trail import ref

from aitm_usage.effort import NativeTurn, Role
from aitm_usage.effort import session_codex_child as settlement
from aitm_usage.effort.store import EffortError


@pytest.fixture
def dispatch(monkeypatch):
    owner, attempt, parent = (UUID(int=key) for key in (1, 2, 3))
    owner_turn, child_turn = "owner-turn", "child-turn"
    child = UUID(int=4)
    args = SimpleNamespace(
        session=owner,
        attempt=attempt,
        child=child,
        child_turn=child_turn,
        owner_turn=owner_turn,
        launch="named-launch",
        working_directory=Mock(resolve=Mock(return_value=Path("/project"))),
        rollout_root=Mock(resolve=Mock(return_value=Path("/logs"))),
        codex=Path("/bin/fixture"),
    )

    def reference(kind, value):
        return ref(f"{kind}:{value}")

    native_parent = NativeTurn(
        "codex",
        "1",
        "desktop",
        ref("account"),
        reference("codex-session", str(owner)),
        reference("codex-turn", f"{owner}:{owner_turn}"),
    )
    expected = SimpleNamespace(
        enrollment=SimpleNamespace(parent_attempt_id=parent, role=Role.WORKER, story=5),
        launch=reference("launch", args.launch),
    )
    parent_expectation = SimpleNamespace(
        native=native_parent,
        enrollment=SimpleNamespace(role=Role.ORCHESTRATOR, story=5),
    )
    store = Mock(
        expected=Mock(
            side_effect=lambda _, name: (
                expected if name == attempt else parent_expectation
            )
        ),
        reference=reference,
    )
    name_by_id = {str(owner): Path("/logs/owner"), str(child): Path("/logs/child")}
    owner_start = (
        json.dumps(
            {
                "type": "event_msg",
                "payload": {"type": "task_started", "turn_id": owner_turn},
            }
        ).encode()
        + b"\n"
    )
    row_by_path = {
        name_by_id[str(owner)]: ((1, 2), owner_start),
        name_by_id[str(child)]: ((1, 3), b'{"payload":{"cli_version":"1"}}\n'),
    }
    monkeypatch.setattr(
        settlement, "_thread_path", lambda codex, project, root, key: name_by_id[key]
    )
    monkeypatch.setattr(settlement, "_read", lambda source: row_by_path[source])
    match = Mock(return_value=owner_turn)
    monkeypatch.setattr(settlement, "find_composer_start", match)
    parent_check = Mock(return_value=owner_turn)
    monkeypatch.setattr(settlement, "codex_child_parent_turn", parent_check)
    pin = Mock()
    monkeypatch.setattr(settlement, "_pin_and_bind", pin)
    capture = Mock(
        return_value=SimpleNamespace(observation=SimpleNamespace(receipt=None))
    )
    monkeypatch.setattr(settlement, "recover_codex_desktop", capture)
    publication = Mock()
    monkeypatch.setattr(settlement, "publish_ready_composer_cohort", publication)
    return SimpleNamespace(
        args=args,
        store=store,
        parent=parent,
        parent_expectation=parent_expectation,
        rows=row_by_path,
        child_path=name_by_id[str(child)],
        match=match,
        parent_check=parent_check,
        pin=pin,
        capture=capture,
        publication=publication,
    )


def test_dispatch_refuses_unbound_owner_before_store_mutation(dispatch):
    dispatch.parent_expectation.native = None
    with pytest.raises(EffortError, match="independently bound owner"):
        settlement.expect_supervised_child(
            dispatch.store,
            dispatch.args.session,
            dispatch.args.attempt,
            dispatch.parent,
            dispatch.args.launch,
        )
    dispatch.store._transaction.assert_not_called()


@pytest.mark.parametrize(
    "fault,reason",
    [
        ("same-session", "authorized dispatch enrollment"),
        ("missing-root", "verified owner dispatch root"),
        ("different-parent", "different direct parent"),
    ],
)
def test_settlement_refuses_inconsistent_dispatch_binding(dispatch, fault, reason):
    if fault == "same-session":
        dispatch.args.child = dispatch.args.session
    elif fault == "missing-root":
        dispatch.match.return_value = None
    else:
        dispatch.parent_check.return_value = "another-owner-turn"
    with pytest.raises(EffortError, match=reason):
        settlement.settle_supervised_child(dispatch.store, dispatch.args)
    dispatch.pin.assert_not_called()
    dispatch.store.accept.assert_not_called()
    dispatch.publication.assert_not_called()


@pytest.mark.parametrize(
    "pending", ["partial-header", "unproved-parent", "unsettled-receipt"]
)
def test_settlement_preserves_pending_without_publication(dispatch, pending):
    if pending == "partial-header":
        identity, payload = dispatch.rows[dispatch.child_path]
        dispatch.rows[dispatch.child_path] = (identity, payload.rstrip(b"\n"))
    elif pending == "unproved-parent":
        dispatch.parent_check.return_value = None
    assert settlement.settle_supervised_child(dispatch.store, dispatch.args) == 3
    assert dispatch.pin.called is (pending == "unsettled-receipt")
    dispatch.store.accept.assert_not_called()
    dispatch.publication.assert_not_called()


def test_settlement_accepts_bound_receipt_without_inventing_a_rate(dispatch):
    receipt = object()
    dispatch.capture.return_value = SimpleNamespace(
        observation=SimpleNamespace(receipt=receipt),
        requests=[SimpleNamespace(model="first"), SimpleNamespace(model="second")],
    )
    assert settlement.settle_supervised_child(dispatch.store, dispatch.args) == 0
    dispatch.store.accept.assert_called_once_with(dispatch.args.session, receipt, None)
    dispatch.publication.assert_called_once_with(
        dispatch.store,
        dispatch.args.session,
        dispatch.parent,
        child=dispatch.args.attempt,
    )


def test_settlement_pin_refuses_edited_prefix_before_binding():
    args = SimpleNamespace(attempt=UUID(int=2), session=UUID(int=1))
    path, identity = Path("/logs/child"), (1, 3)
    pinned = [
        (str(path), identity, len(b"expected"), hashlib.sha256(b"expected").hexdigest())
    ]
    db = Mock()
    db.execute.return_value.fetchone.return_value = (json.dumps(pinned),)
    store = Mock(_transaction=Mock(return_value=nullcontext(db)))
    with pytest.raises(EffortError, match="retained source changed"):
        settlement._pin_and_bind(
            store, args, ref("launch"), None, [(path, identity, b"modified")]
        )
    store._bind.assert_not_called()
