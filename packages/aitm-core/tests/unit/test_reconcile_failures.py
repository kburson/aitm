"""Keep retained reconciliation state safe when authority or the exact inputs change."""

from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.common import LocalOutcome
from aitm_core.store import reconcile as reconciliation
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness
from aitm_core.store.reconcile import Resolution, reconcile

_RETAINED = Snapshot("store", "1" * 40, "2" * 40)
_SHARED = Snapshot("store", "3" * 40, "4" * 40)
_DRIFT = Snapshot("store", "5" * 40, "6" * 40)
_POLICY = "a" * 64
_PATH = ".aitm/stories/000/42/description.md"


def _operation(identity, *, path=_PATH, policy=_POLICY):
    read = SimpleNamespace(path=path, digest="0" * 64)
    change = SimpleNamespace(
        writes=(SimpleNamespace(path=path),), events=(), read_set=(read,)
    )
    return SimpleNamespace(operation_id=identity, policy_digest=policy, change=change)


@pytest.mark.parametrize(
    ("condition", "expected", "message"),
    [
        ("missing recovery ref", LocalOutcome.CONFLICT, "retained publication history"),
        ("replacement reuses identity", LocalOutcome.CONFLICT, "new identity"),
        (
            "replacement writes different path",
            LocalOutcome.CONFLICT,
            "original write scope",
        ),
        ("shared tip drifts", LocalOutcome.CONFLICT, "exact verified shared tip"),
        ("policy changed", LocalOutcome.CONFLICT, "different policy"),
        (
            "local moves before transaction",
            LocalOutcome.CONFLICT,
            "local planning moved",
        ),
        ("replacement read set differs", LocalOutcome.CONFLICT, "replacement read set"),
        ("compare and swap loses", LocalOutcome.CONFLICT, "local planning moved"),
        (
            "authority unavailable",
            LocalOutcome.UNAVAILABLE,
            "retained history unreadable",
        ),
    ],
)
def test_reconcile_does_not_overwrite_verified_prefix_when_inputs_are_not_current(
    condition, expected, message, monkeypatch
):
    original = _operation("original")
    replacement = {
        "replacement reuses identity": original,
        "replacement writes different path": _operation("new", path=".aitm/other.md"),
        "policy changed": _operation("new", policy="b" * 64),
        "replacement read set differs": _operation("new"),
    }.get(condition)
    retained = None if condition == "missing recovery ref" else _RETAINED.revision
    swap = Mock(return_value=False)
    repo = SimpleNamespace(
        tip=lambda: _RETAINED,
        ref="refs/heads/planning",
        _oid=lambda oid: oid,
        read_exact_ref=lambda _: retained,
        read_tree=lambda rev: {
            _RETAINED.revision: _RETAINED,
            _SHARED.revision: _SHARED,
        }[rev],
        compare_and_swap=swap,
    )
    installation = SimpleNamespace(
        repository=repo,
        policy_ref=lambda _: "refs/heads/trunk",
        store=SimpleNamespace(model_copy=lambda **_: object()),
    )
    qualify = Mock(return_value=original)
    if condition == "authority unavailable":
        qualify.side_effect = OSError("retained history unreadable")
    publisher = SimpleNamespace(
        request=qualify,
        _recovery_ref=lambda _: "refs/recovery/fixed",
        record=lambda *_: object(),
        retain_supersession=Mock(),
    )
    monkeypatch.setattr(reconciliation, "Publisher", lambda *_: publisher)
    preflight = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(source=SimpleNamespace(digest=_POLICY)),
        views=SimpleNamespace(
            shared=SimpleNamespace(
                status=ContinuityStatus.VERIFIED,
                valid_tip=_DRIFT.revision
                if condition == "shared tip drifts"
                else _SHARED.revision,
            ),
            local=SimpleNamespace(observed_commit="7" * 40),
            code_freshness=Freshness.FRESH,
        ),
    )
    monkeypatch.setattr(reconciliation, "preflight_policy", lambda *_, **__: preflight)
    validate = Mock()

    @contextmanager
    def gate(*_):
        yield validate

    target = SimpleNamespace(
        _gate=gate,
        snapshot=lambda: (
            _DRIFT if condition == "local moves before transaction" else _RETAINED
        ),
        read=lambda *_: {_PATH: b"The verified shared bytes"},
    )
    monkeypatch.setattr(reconciliation, "backend", lambda *_, **__: target)
    write = Mock()
    monkeypatch.setattr(reconciliation, "mutate", write)

    result = reconcile(
        installation,
        "original",
        Resolution(_RETAINED.revision, _SHARED.revision, replacement),
    )
    assert result.command.local == expected
    assert message in result.command.evidence[0]
    write.assert_not_called()
    publisher.retain_supersession.assert_not_called()
    if condition == "compare and swap loses":
        swap.assert_called_once_with(_SHARED.revision, _RETAINED.revision)
        validate.assert_called_once_with(_RETAINED, _SHARED)
    else:
        swap.assert_not_called()
