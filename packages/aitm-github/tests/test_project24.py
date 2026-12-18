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
        observe=observe,
        advance=run,
        authorized=lambda s, op: True,
        confirmed=lambda s, op: False,
    )
    t = Terminal(scope, "op", host)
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
    host.confirmed = lambda s, op: bool(calls)
    assert t.finish(scope, "op")
    assert t.finish(scope, "op")
    assert calls == ["op"]
    values["board-terminal"] = False
    with pytest.raises(Hold):
        t.finish(scope, "op")
    assert calls == ["op"]
