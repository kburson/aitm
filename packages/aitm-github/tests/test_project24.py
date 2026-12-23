import json
from pathlib import Path

import pytest
from aitm_core.providers.housekeeping import Hold

from aitm_github.project24 import (
    PROJECT,
    MappingApproval,
    disposition,
    item_value,
    options,
)


def sample():
    return json.loads(Path(__file__).with_name("disposition.json").read_text())


def test_schema():
    fields = sample()
    for gql in (
        None,
        {},
        {"options": []},
        {"options": [{}], "pageInfo": {"hasNextPage": True}},
    ):
        assert disposition(fields, gql)["Delivered"] == "87423121"
    row = fields[0]
    gql = {
        "id": row["node_id"],
        "dataType": "SINGLE_SELECT",
        "options": [{"id": o["id"], "name": o["name"]["raw"]} for o in row["options"]],
        "pageInfo": {"hasNextPage": False},
    }
    assert disposition(fields, gql) == disposition(fields)
    gql["options"][0]["name"] = "wrong"
    with pytest.raises(Hold):
        disposition(fields, gql)
    for bad in (
        [],
        fields * 2,
        [row | {"id": "444515137"}],
        [row | {"options": []}],
        [row | {"options": row["options"] * 2}],
        [row | {"issue_field_id": 1}],
    ):
        with pytest.raises(Hold):
            disposition(bad)


def test_item():
    field = {
        "id": 444515137,
        "issue_field_id": 49931193,
        "data_type": "single_select",
        "value": None,
        "name": "Disposition",
    }
    assert item_value([field]) is None
    for bad in ([], [field, field], [{k: v for k, v in field.items() if k != "value"}]):
        with pytest.raises(Hold):
            item_value(bad)
    assert item_value([field | {"value": sample()[0]["options"][1]}]) == "87423121"


def test_mapping_approval():
    from dataclasses import replace

    pairs = tuple(disposition(sample()).items())
    approval = MappingApproval(
        "installation", PROJECT, 444515137, "v1", pairs, "owner-receipt"
    )

    def mappings(a):
        return dict(
            options("installation", sample(), a, lambda proof: proof == approval)
        )

    assert mappings(approval)["delivered"] == "87423121"
    assert {"87423120", "87423126"}.isdisjoint(mappings(approval).values())
    for bad in (
        None,
        replace(approval, choices=pairs[:-1]),
        replace(approval, install="other"),
        replace(approval, receipt=""),
    ):
        with pytest.raises(Hold):
            mappings(bad)


def test_identity_in_binding():
    from aitm_core.housekeeping.model import Target

    from aitm_github.project24 import ProjectBindings

    target = Target("kburson/aitm", 1244, "disposition")
    for items in ((), ((1244, "item"), (1245, "item")), ((1244, "a"), (1244, "b"))):
        with pytest.raises(Hold):
            ProjectBindings(target.authority, items, tuple(sample())).lookup(target)
    binding = ProjectBindings(target.authority, ((1244, "a"),), tuple(sample())).lookup(
        target
    )
    assert not binding.writable
    assert binding.project == PROJECT and binding.field_id == "444515137"


@pytest.mark.parametrize(
    "bad",
    [
        {"name": "BLOCKED"},
        {"id": 87423120},
        {"alias": "BLOCKED", "name": {}},
        {"name": {"raw": "blocked"}},
    ],
)
def test_wrong_wire_type(bad):
    fields = sample()
    fields[0]["options"][0].update(bad)
    with pytest.raises(Hold):
        disposition(fields)


def test_failed_authority_even_with_seven_matching_ids():
    from dataclasses import replace

    from aitm_github.project24 import authorized_option

    pairs = tuple(disposition(sample()).items())
    approval = MappingApproval(
        "installation", PROJECT, 444515137, "v1", pairs, "owner-receipt"
    )
    for a, outcome, check in [
        (approval, "delivered", False),
        (replace(approval, version="v0"), "delivered", True),
        *((approval, v, True) for v in ("BLOCKED", "Deferred", "unverified")),
    ]:
        with pytest.raises(Hold):
            authorized_option("installation", sample(), a, lambda proof: check, outcome)
    assert (
        authorized_option(
            "installation", sample(), approval, lambda _: True, "delivered"
        )
        == "87423121"
    )


def test_paginated_contract():
    from aitm_github.live_housekeeping import Page, list_project_fields

    root = sample()[0]["project_url"] + "/fields"
    for change in ("original", "name", "field"):
        data = sample()
        if change == "name":
            del data[0]["options"][0]["name"]["raw"]
        if change == "field":
            data[0]["issue_field_id"] = 0
        pages = {
            root: Page([{"id": 1}], root + "?page=2"),
            root + "?page=2": Page(data),
        }
        rows = list_project_fields(pages.__getitem__, "kburson", 24)
        if change == "original":
            assert disposition(rows)["Delivered"] == "87423121"
        else:
            with pytest.raises(Hold):
                disposition(rows)


def test_session_bound_terminal():
    from types import SimpleNamespace as NS

    from aitm_core.housekeeping.model import Observation, Scope

    from aitm_github.adoption import Terminal

    scope = Scope(
        "store",
        "kburson/aitm",
        77,
        PROJECT,
        "item",
        "cycle",
        1,
        "rev",
        "graph",
        "policy",
        "workflow",
        "evidence",
        1,
        2,
        "delivered",
        "hosted",
    )
    calls = []
    values = {"issue-closed": False, "board-terminal": False}

    def observe(s, t):
        return Observation(values[t.field], "v")

    def run(s, op):
        calls.append(op)
        values.update({"issue-closed": True, "board-terminal": True})

    host = NS(
        isolated_pilot=lambda s: True,
        pending=lambda s, op: False,
        observe=observe,
        advance=run,
        authorized=lambda s, op: True,
        confirmed=lambda s, op: False,
    )
    from dataclasses import replace

    with pytest.raises(Hold):
        Terminal(scope, "op", host, lambda: True).finish(scope, "op")
    assert not calls
    scope = replace(scope, repo="owner/pilot", project="pilot")
    t = Terminal(scope, "op", host, lambda: True)
    with pytest.raises(Hold):
        t.finish(scope, "wrong")
    values["issue-closed"] = True
    with pytest.raises(Hold):
        t.finish(scope, "op")
    assert not calls
    values["issue-closed"] = False
    host.authorized = lambda s, op: False
    with pytest.raises(Hold):
        t.finish(scope, "op")
    host.authorized = lambda s, op: True
    host.pending = lambda s, op: True
    host.probe = lambda s, op: False
    with pytest.raises(Hold):
        t.finish(scope, "op")
    assert not calls
    host.pending = lambda s, op: False
    host.confirmed = lambda s, op: bool(calls)
    assert t.finish(scope, "op")
    assert t.finish(scope, "op")
    assert calls == ["op"]
    values["board-terminal"] = False
    with pytest.raises(Hold):
        t.finish(scope, "op")
    assert calls == ["op"]


def test_runtime_handoff_and_verified_rest_binding():
    from types import SimpleNamespace as NS

    from aitm_core.housekeeping.hosted import Receipt
    from aitm_core.housekeeping.model import Scope
    from aitm_core.services import ServicePorts

    from aitm_github import extension
    from aitm_github.adoption import authorized_session, runtime
    from aitm_github.live_housekeeping import Page

    scope = Scope(
        "store",
        "kburson/aitm",
        77,
        PROJECT,
        "item",
        "cycle",
        1,
        "rev",
        "graph",
        "policy",
        "workflow",
        "evidence",
        1,
        2,
        "abandoned",
        "hosted",
    )
    approval = MappingApproval(
        "store",
        PROJECT,
        444515137,
        "v1",
        tuple(disposition(sample()).items()),
        "receipt",
    )
    mapping = options("store", sample(), approval, lambda r: True)
    req = NS(
        operation="op",
        proof=None,
        revision="rev",
        installation=NS(store=NS(store_uuid="store"), code_repository=scope.repo),
        life=NS(story_id=77, kind="story"),
        generation=1,
        policy="policy",
        profile=NS(source=NS(digest="workflow")),
        outcome="abandoned",
        slots=(("onEnter", "core.closeout.update-disposition"),),
        reversal=False,
    )
    host = NS(
        scope=scope,
        operation="op",
        authorized=lambda *a: True,
        resolve=lambda request: scope,
        read=lambda request, k: Receipt(scope, "op", k, mapping, "digest"),
        authenticate=lambda r: True,
        get=lambda url: Page(sample()),
        mapping=approval,
        authenticate_mapping=lambda r: True,
    )
    session = NS(
        authenticated=lambda: True,
        matches=lambda *a: True,
        phase=lambda request: NS(access="bound", ports=ServicePorts()),
        handoff=lambda r: False,
        coordinator=lambda r: host,
    )
    assert runtime("installation", "policy") is None
    with authorized_session(session):
        bound = extension().managed_lifecycle.factory("installation", "policy")
        phase = NS(operation="signoff")
        with pytest.raises(Hold):
            bound.resolve_hosted_phase(phase)
        session.handoff = lambda r: True
        ports = bound.resolve_hosted_phase(phase).ports
        assert ports.housekeeping_basis(req).accepted["options"] == mapping
        host.authenticate_mapping = lambda r: False
        with pytest.raises(Hold):
            ports.housekeeping_basis(req)
        host.authenticate_mapping = lambda r: True
    with pytest.raises(Hold):
        ports.housekeeping_basis(req)


def test_partial_close_probe_and_published_audit():
    from types import SimpleNamespace as NS

    from aitm_core.housekeeping.model import Observation, Scope

    from aitm_github import extension
    from aitm_github.adoption import Terminal, authorized_session

    scope = Scope(
        "store",
        "owner/pilot",
        3,
        "pilot",
        "item",
        "cycle",
        1,
        "rev",
        "graph",
        "policy",
        "workflow",
        "evidence",
        1,
        2,
        "delivered",
        "hosted",
    )
    calls = []
    host = NS(
        authorized=lambda s, op: True,
        isolated_pilot=lambda s: True,
        confirmed=lambda s, op: bool(calls),
        pending=lambda s, op: True,
        observe=lambda s, t: Observation(t.field == "issue-closed" or bool(calls), "v"),
    )

    def probe(s, op):
        calls.append(op)
        return True

    host.probe = probe
    terminal = Terminal(scope, "op", host, lambda: True)
    assert terminal.finish(scope, "op") and calls == ["op"]
    session = NS(
        authenticated=lambda: True,
        published=lambda n: ("op", terminal),
        verify_publication=lambda s, op: True,
    )
    with authorized_session(session):
        bound = extension().backlog_factory()
        assert bound.housekeeping_audit(3) == (scope, terminal)
        assert bound.published_manifest(scope, "op")
        assert not bound.published_manifest(scope, "bad")
    with pytest.raises(Hold):
        bound.housekeeping_audit(3)


def test_ordinary_observer_is_not_a_general_phase():
    from types import SimpleNamespace as NS

    from aitm_github.adoption import Runtime, authorized_session

    session = NS(
        authenticated=lambda: True,
        matches=lambda *_: True,
        phase=lambda _: pytest.fail("unexpected generic phase"),
    )
    with authorized_session(session):
        runtime = Runtime(session, "installation", "policy")
        generic = NS(operation="delivery.observe")
        assert runtime.resolve_hosted_phase(generic) is None
        assert runtime.observe_ordinary_merge(generic) is None


@pytest.mark.parametrize(
    "case",
    [
        "ok",
        "expired",
        "binding",
        "withdrawn",
        "bad_receipt",
        "missing",
        "unbound",
        "unavailable",
    ],
)
def test_scoped_merge_receipt(case):
    from types import SimpleNamespace as NS

    from aitm_core.delivery.remote import OrdinaryMergeReceipt, OrdinaryMergeRequest

    from aitm_github.adoption import Runtime, authorized_session

    policy = NS(
        revision="1" * 40, source=NS(digest="b" * 64), workflow=NS(digest="c" * 64)
    )
    install = NS(
        store=NS(store_uuid="fixture"),
        code_remote="origin",
        code_repository="fixture-code",
    )
    target = dict(repository="fixture-code", ref="refs/heads/trunk")
    source = dict(
        kind="code",
        repository="fixture-code",
        scope=target["ref"],
        base="1" * 40,
        head="2" * 40,
        tree="3" * 40,
        input_manifest="d" * 64,
    )
    review = dict(
        story=12,
        attempt="a",
        generation=2,
        review_id="r",
        activation_event="e",
        capsule_digest="a" * 64,
        policy_digest=policy.source.digest,
        activation_capture="e" * 64,
        reviewed=source,
        proof_refs=("review",),
    )
    request = OrdinaryMergeRequest(
        inputs=dict(
            target=target,
            previous_target=source["base"],
            merge_base=source["base"],
            method="merge",
            review=review,
        ),
        installation="fixture",
        remote="origin",
        generation=2,
        binding="lease",
        session="holder",
        planning="4" * 40,
        policy=policy.source.digest,
        workflow=policy.workflow.digest,
        revision=policy.revision,
    )
    seen = []

    def read(req):
        seen.append(req)
        if case == "withdrawn":
            session.authenticated = lambda: False
        if case == "unavailable":
            raise OSError("private details")
        return OrdinaryMergeReceipt(
            operation_id=req.operation_id if case != "bad_receipt" else "0" * 64,
            observation=dict(
                target=target,
                previous=source["base"],
                result="5" * 40,
                method="merge",
                authority="origin",
                proof_refs=("pr:12",),
            ),
        )

    session = NS(
        authenticated=lambda: True,
        matches=lambda *_: case != "binding",
        observe_ordinary_merge=read,
        phase=lambda _: pytest.fail("generic phase"),
    )
    runtime = Runtime(session, install, policy)
    with authorized_session(session):
        assert runtime.resolve_hosted_phase(request) is None
        if case == "expired":
            session.authenticated = lambda: False
        if case == "missing":
            del session.observe_ordinary_merge
        if case != "unbound":
            result = runtime.observe_ordinary_merge(request)
    if case == "unbound":
        result = runtime.observe_ordinary_merge(request)
    assert (result is not None) == (case == "ok")
    if seen:
        assert seen[0] is request
    assert len(seen) == int(case in ("ok", "withdrawn", "bad_receipt", "unavailable"))
