from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from test_effort_trail import ref
from test_monitor_types_unit import codex_observation

from aitm_usage import monitor_writer
from aitm_usage.ledger import _DeliveryReceipt
from aitm_usage.monitor_journal import _DeliveryClaim, _DeliveryRefused
from aitm_usage.monitor_types import MonitorRevision


def delivery():
    identity = SimpleNamespace(project_id=UUID(int=1), key_id="same-key")
    registry = SimpleNamespace(view=Mock(), lease=object())
    journal = Mock(_writer=registry)
    writer = Mock(identity=identity, root=Path("/fixture"))
    registered = SimpleNamespace(state="directory-state", adopted_key_id=None)
    return (
        monitor_writer.ProjectDelivery(journal, writer, identity, registered),
        journal,
        writer,
    )


def test_delivery_refuses_an_identity_changed_after_attachment(monkeypatch):
    attached, _, writer = delivery()
    monkeypatch.setattr(
        monitor_writer, "_project", lambda view, project_id: attached._registered
    )
    monkeypatch.setattr(
        monitor_writer, "_directory", lambda root, private: "different-directory-state"
    )
    with pytest.raises(_DeliveryRefused, match="identity changed"):
        attached._require_current()
    writer._commit_monitor_delivery.assert_not_called()


def test_delivery_rechecks_the_durable_claim_before_writing(monkeypatch):
    attached, journal, writer = delivery()
    monkeypatch.setattr(
        monitor_writer.ProjectDelivery, "_require_current", lambda self: None
    )
    claim = SimpleNamespace(key=ref("claim"), revision=1)
    ticket = _DeliveryClaim(claim, "service", "digest")
    journal.reserve_delivery.return_value = None
    with pytest.raises(_DeliveryRefused, match="No current verified destination claim"):
        attached.commit(ticket)
    journal.reserve_delivery.assert_called_once_with(claim.key, claim.revision)
    writer._commit_monitor_delivery.assert_not_called()


def test_delivery_readback_rejects_receipts_from_different_write(monkeypatch):
    attached, _, writer = delivery()
    monkeypatch.setattr(
        monitor_writer.ProjectDelivery, "_require_current", lambda self: None
    )
    row = MonitorRevision(ref("row"), 1, codex_observation())
    monkeypatch.setattr(
        monitor_writer.ProjectDelivery, "_monitor_revision", lambda self, ticket: row
    )
    observed = _DeliveryReceipt(
        UUID(int=8), "another-key", row.key, 1, 1, 1, "claim", "payload"
    )
    with pytest.raises(_DeliveryRefused, match="another write"):
        attached._readback(None, observed)
    writer._monitor_delivery_receipt.assert_not_called()
