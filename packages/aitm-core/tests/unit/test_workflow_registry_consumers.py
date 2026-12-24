"""Check registry consumers at the boundary before either can initiate work."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core import recovery
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import RECOVERY_CHECKPOINT_GUARD
from aitm_core.machine.slots import WORKFLOW_BUILTINS
from aitm_core.reviews import activation


def _consumer(monkeypatch, module, guard, enabled):
    policy = SimpleNamespace(
        config=SimpleNamespace(extensions=SimpleNamespace(enabled=()))
    )
    edge = SimpleNamespace(kind="normal", target=HOSTED_DELIVERY.review)
    profile = SimpleNamespace(
        evidence_reopen_edge=lambda _: edge,
        ordinary_edges=[edge],
        states=[SimpleNamespace(id=edge.target, on_enter=[guard])],
    )
    monkeypatch.setattr(module, "load_profile", lambda _: profile)

    def registry(selected, declarations, *, builtins):
        assert selected is policy
        assert builtins is WORKFLOW_BUILTINS
        slots = [slot for slot in builtins if enabled or slot.id != guard]
        return load_extensions(selected, declarations, builtins=slots)

    monkeypatch.setattr(module, "load_extensions", registry)
    return policy, edge, SimpleNamespace(extension_declarations=())


@pytest.mark.parametrize("enabled", [False, True])
def test_reopen_registry_guard(monkeypatch, enabled):
    policy, edge, ports = _consumer(
        monkeypatch, recovery, RECOVERY_CHECKPOINT_GUARD, enabled
    )
    view = SimpleNamespace(checked=SimpleNamespace(policy=policy))
    basis = SimpleNamespace(edge=edge)
    authority = SimpleNamespace(
        authority_id="id", origin=SimpleNamespace(session="agent", reason="retry")
    )

    class IdentityRequested(Exception):
        pass

    identity = Mock(side_effect=IdentityRequested)
    monkeypatch.setattr(recovery, "_id", identity)
    if enabled:
        with pytest.raises(IdentityRequested):
            recovery._reopen_operation(view, basis, authority, None, ports)
        identity.assert_called_once_with("reopen", ["id", "agent", "retry"])
    else:
        with pytest.raises(
            recovery.RecoveryHold, match="^recovery-checkpoint-guard-unavailable$"
        ):
            recovery._reopen_operation(view, basis, authority, None, ports)
        identity.assert_not_called()


@pytest.mark.parametrize("enabled", [False, True])
def test_local_basis_registry_guard(monkeypatch, enabled):
    policy, _, ports = _consumer(
        monkeypatch, activation, HOSTED_DELIVERY.candidate_guard, enabled
    )
    view = SimpleNamespace(
        policy=policy,
        authority=SimpleNamespace(
            ports=ports, workspace=SimpleNamespace(installation=object())
        ),
        binding=object(),
        checked=object(),
        snapshot=object(),
        raw=b"",
    )
    qualify = Mock(return_value=object())
    monkeypatch.setattr(activation, "qualify_local_candidate", qualify)
    monkeypatch.setattr(activation, "_in_review", lambda _: False)
    if enabled:
        assert activation._local_basis(view) is qualify.return_value
        qualify.assert_called_once()
    else:
        with pytest.raises(
            activation.ReviewUnavailable,
            match=r"^The committed workflow has no configured local Review admission\.$",
        ):
            activation._local_basis(view)
        qualify.assert_not_called()
