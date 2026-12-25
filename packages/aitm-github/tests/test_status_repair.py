"""Independent raw reads and interrupted one-field repair."""

import json
from dataclasses import replace
from hashlib import sha256
from unittest.mock import Mock

import pytest
import test_projection_reader
from aitm_core.providers.housekeeping import Hold
from aitm_core.providers.projection_recovery import verified
from test_projection_reader import published

from aitm_github.project import SET
from aitm_github.projection_reader import Status, read_status
from aitm_github.source import digest
from aitm_github.status_repair import Publication, RepairGrant, StatusRepair

reader_fixture = test_projection_reader.port

BEFORE = "2026-12-24T12:00:00Z"
AFTER = "2026-12-24T12:01:00Z"


def child(b):
    data = dict(
        kind="story",
        source_kind="plan-entry",
        source_id="2:first",
        source_digest="f" * 64,
        issue=f"github:{b.repository}#{b.issue}",
        parent=2,
        source_intent=b.operation,
        initial_state=dict(
            workflow_id="aitm-delivery",
            revision=b.workflow,
            state_id="backlog",
            label="Backlog",
            terminal=False,
        ),
        delivery_target=dict(repository=b.repository, ref="refs/heads/trunk"),
    )
    return (
        json.dumps(
            dict(
                v=1,
                id="tx:graduation:1",
                ts=BEFORE,
                type="core.story.graduated",
                story=b.issue,
                actor=dict(kind="tool", harness="aitm-cli"),
                operation_id=b.transaction,
                sequence=1,
                prior_log_digest=sha256(b"").hexdigest(),
                data=data,
                policy_digest=b.policy,
            )
        )
        + "\n"
    ).encode()


@pytest.fixture
def case(reader_fixture):
    reader = reader_fixture
    b = published().model_copy(update={"source": digest(["plan-entry", 2, "first"])})
    reader = replace(reader, grant=reader.grant.model_copy(update={"binding": b}))
    node = reader.read.return_value["data"]["node"]
    node["updatedAt"] = BEFORE
    owner, status = node["fieldValues"]["nodes"]
    status.update(optionId="dev", name="Dev")
    raw = child(b)
    pin = RepairGrant(
        reader.scope,
        reader.grant,
        reader.viewer,
        "window",
        sha256(raw).hexdigest(),
        "dev",
        Status("dev", "Dev", owner["text"], BEFORE),
    )
    store = Mock(return_value=Publication(b.publication, raw))

    def publish(pin, body):
        store.return_value = Publication("9" * 40, raw, b.publication, body)

    ledger = {}

    def consume(key, value):
        if key in ledger:
            return False
        ledger[key] = value
        return True

    def send(payload):
        assert ledger
        assert payload == dict(
            query=SET,
            variables=dict(
                project="project",
                item="I1",
                field="Status-id",
                value=dict(singleSelectOptionId="backlog"),
            ),
        )
        status.update(optionId="backlog", name="Backlog")
        node["updatedAt"] = AFTER

    return StatusRepair(
        pin,
        reader,
        store,
        Mock(side_effect=publish),
        Mock(return_value=7),
        Mock(return_value=True),
        Mock(side_effect=consume),
        ledger.get,
        Mock(side_effect=send),
    )


def node(c):
    return c.reader.read.return_value["data"]["node"]


def test_default_signed_reader_rejects_dev(reader_fixture):
    n = reader_fixture.read.return_value["data"]["node"]
    n.update(updatedAt=BEFORE)
    n["fieldValues"]["nodes"][1].update(optionId="dev", name="Dev")
    assert read_status(reader_fixture, "dev").name == "Dev"
    assert not verified(reader_fixture, published(), lambda: True)


def test_noop(case):
    node(case)["fieldValues"]["nodes"][1].update(optionId="backlog", name="Backlog")
    prior = replace(case.pin.prior, option="backlog", name="Backlog")
    assert replace(case, pin=replace(case.pin, prior=prior)).run() == prior
    case.consume.assert_not_called()
    case.send.assert_not_called()
    case.reader.records.assert_not_called()


def test_success(case):
    assert case.run().version == AFTER
    assert replace(case).run().version == AFTER
    case.publish.assert_called_once()
    case.consume.assert_called_once()
    case.send.assert_called_once()


def test_loss(case):
    send = case.send.side_effect

    def lost(payload):
        send(payload)
        raise TimeoutError

    case.send.side_effect = lost
    with pytest.raises(Hold):
        case.run()
    case.publish.assert_not_called()
    assert replace(case).run().option == "backlog"
    for pin in (
        replace(case.pin, window="renewed"),
        replace(case.pin, prior=replace(case.pin.prior, version=AFTER)),
    ):
        with pytest.raises(Hold):
            replace(case, pin=pin).run()
    case.send.assert_called_once()
    case.consume.assert_called_once()


@pytest.mark.parametrize(
    "mode",
    [
        "prior",
        "owner",
        "version",
        "wrong",
        "ambiguous",
        "writer",
        "competitor",
        "expiry",
        "native",
        "foreign",
        "claim",
        "missing",
        "revoked",
        "published",
        "clock",
    ],
)
def test_refusal(case, mode):
    n = node(case)
    if mode == "prior":
        n["fieldValues"]["nodes"][1]["optionId"] = "other"
    if mode == "owner":
        n["fieldValues"]["nodes"][0]["text"] = "other"
    if mode == "version":
        n["updatedAt"] = AFTER
    if mode == "wrong":
        n["content"]["number"] = 2
    if mode == "ambiguous":
        n["fieldValues"]["nodes"] *= 2
    if mode == "writer":
        case.writer.return_value = 9
    if mode == "competitor":
        case.exclusive.return_value = False
    if mode == "expiry":
        g = case.pin.grant.model_copy(update={"expires": 1})
        case = replace(
            case, pin=replace(case.pin, grant=g), reader=replace(case.reader, grant=g)
        )
    if mode == "native":
        case.load.return_value = replace(case.load.return_value, events=b"")
    if mode == "foreign":
        case.load.return_value = replace(case.load.return_value, tip="1" * 40)
    if mode == "claim":
        case = replace(case, lookup=lambda _: "conflict")
    if mode == "missing":
        case = replace(case, lookup=lambda _: None)
    if mode == "revoked":
        case.reader.authorized.return_value = False
    if mode == "published":
        case.load.return_value = replace(case.load.return_value, evidence=b"bad")
    if mode == "clock":
        n["updatedAt"] = "missing"
    with pytest.raises(Hold):
        case.run()
    case.send.assert_not_called()


@pytest.mark.parametrize("mode", ["version", "interrupted", "competing"])
def test_after_consume(case, mode):
    consume = case.consume.side_effect

    def drift(*args):
        assert consume(*args)
        if mode == "version":
            node(case)["updatedAt"] = AFTER
        if mode == "interrupted":
            raise TimeoutError
        if mode == "competing":
            case.exclusive.return_value = False
        return True

    case.consume.side_effect = drift
    with pytest.raises(Hold):
        case.run()
    node(case)["updatedAt"] = BEFORE
    case.exclusive.return_value = True
    with pytest.raises(Hold):
        replace(case).run()
    case.consume.assert_called_once()
    case.send.assert_not_called()


@pytest.mark.parametrize(
    "mode", ["unchanged", "post-publication", "publication", "post-owner"]
)
def test_late_drift(case, mode):
    action = case.send if mode == "unchanged" else case.publish
    original = action.side_effect

    def drift(*args):
        original(*args)
        if mode == "publication":
            case.load.return_value = replace(case.load.return_value, evidence=b"wrong")
        elif mode == "post-owner":
            node(case)["fieldValues"]["nodes"][0]["text"] = "changed"
        else:
            node(case)["updatedAt"] = BEFORE

    action.side_effect = drift
    with pytest.raises(Hold):
        case.run()
    with pytest.raises(Hold):
        replace(case).run()
    case.send.assert_called_once()


@pytest.mark.parametrize("change", ["state", "operation", "policy", "issue", "source"])
def test_foreign_native_even_with_matching_hash(case, change):
    event = json.loads(case.load.return_value.events)
    if change == "state":
        event["data"]["initial_state"].update(state_id="dev", label="Dev")
    if change == "operation":
        event["data"]["source_intent"] = "other"
    if change == "policy":
        event["policy_digest"] = "0" * 64
    if change == "issue":
        event["story"] = 3
    if change == "source":
        event["data"]["source_id"] = "2:other"
    raw = (json.dumps(event) + "\n").encode()
    case.load.return_value = replace(case.load.return_value, events=raw)
    with pytest.raises(Hold):
        replace(
            case, pin=replace(case.pin, events_sha256=sha256(raw).hexdigest())
        ).run()
    case.consume.assert_not_called()
    case.send.assert_not_called()
