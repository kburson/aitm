import pytest
from aitm_core.providers.housekeeping import Hold

from aitm_github.live_housekeeping import Page, list_project_fields

ROOT = "https://api.github.com/users/kburson/projectsV2/24/fields"


def test_list():
    values = {
        ROOT: Page([{"id": 1}], ROOT + "?page=2"),
        ROOT + "?page=2": Page([{"id": 2}]),
    }
    assert list_project_fields(values.__getitem__, "kburson", 24) == [
        {"id": 1},
        {"id": 2},
    ]
    for bad in (
        ROOT,
        ROOT.replace("/24/", "/26/"),
        "https://invalid.example/fields",
        ROOT + "?page=3",
    ):
        values[ROOT] = Page([{"id": 1}], bad)
        with pytest.raises(Hold):
            list_project_fields(values.__getitem__, "kburson", 24)


def test_live():
    from types import SimpleNamespace

    from aitm_core.providers.housekeeping import (
        Claim,
        Delta,
        FieldBinding,
        Scope,
        Target,
    )

    from aitm_github.live_housekeeping import BASE, Live

    scope = Scope(
        "id",
        "kburson/aitm",
        1,
        "project",
        "item",
        "cycle",
        1,
        "revision",
        "graph",
        "policy",
        "workflow",
        "evidence",
        1,
        2,
        "open",
        "hosted",
    )
    target = Target(scope.repo, 1, "rank")
    binding = FieldBinding(target, "project", "item", "5", "number", True)
    url = ROOT.removesuffix("/fields")
    cell = {"id": 5, "data_type": "number", "value": None}
    content = {
        "node_id": "issue",
        "repository_url": BASE + "/repos/" + scope.repo,
        "number": 1,
    }
    row = {
        "content": content,
        "node_id": "item",
        "project_url": url,
        "updated_at": "now",
        "fields": [cell],
    }
    pages = {
        BASE + "/user": Page({"id": 42}),
        url: Page({"node_id": "project"}),
        url + "/items/7?fields=5": Page(row),
    }
    live = Live(
        pages.__getitem__,
        scope,
        42,
        "kburson",
        24,
        7,
        "issue",
        SimpleNamespace(lookup=lambda t: binding),
    )
    prior = live.observe(scope, target)
    assert prior.value is None
    delta = Delta(target, prior, 3)
    claim = Claim("key", scope, delta)
    with pytest.raises(Hold, match="manually"):
        live.apply(scope, delta, claim)

    def send(d, k):
        assert d == delta and k == "key"
        cell["value"] = 3
        raise TimeoutError

    live.capabilities[scope, binding] = send
    with pytest.raises(TimeoutError):
        live.apply(scope, delta, claim)
    assert live.observe(scope, target).value == 3
    with pytest.raises(Hold):
        live.apply(scope, delta, claim)
    for obj, key, value in [
        (content, "node_id", "foreign"),
        (row, "fields", [cell, cell]),
        (pages, BASE + "/user", Page({"id": 0})),
    ]:
        old = obj[key]
        obj[key] = value
        with pytest.raises(Hold):
            live.observe(scope, target)
        obj[key] = old
    del cell["value"]
    with pytest.raises(Hold):
        live.observe(scope, target)

    from dataclasses import replace

    link = {"number": 4, "url": BASE + "/repos/" + scope.repo + "/pulls/4"}
    for kind, wire, expected in [
        ("text", {"raw": "partial"}, "partial"),
        ("linked_pull_requests", [link], (4,)),
    ]:
        binding = replace(binding, data_type=kind, writable=False)
        cell.update(data_type=kind, value=wire)
        assert live.observe(scope, target).value == expected
    for bad in ([link, link], [dict(link, url="foreign")], {}):
        cell["value"] = bad
        with pytest.raises(Hold):
            live.observe(scope, target)


def test_wire(monkeypatch):
    import json
    from unittest.mock import Mock

    from aitm_github import live_housekeeping as live

    raw = json.loads(WIRE)
    pages = {ROOT: Page([{"id": 22}], ROOT + "?page=2"), ROOT + "?page=2": Page(raw)}
    got = list_project_fields(pages.__getitem__, "kburson", 24)
    assert got[1] is raw[0] and got[1]["options"][0]["name"]["raw"] == "BLOCKED"
    conn = Mock()
    monkeypatch.setattr(live, "HTTPSConnection", lambda *args, **kwargs: conn)
    response = conn.getresponse.return_value
    response.status = 403
    with pytest.raises(Hold, match="permission"):
        list_project_fields(live.rest("fake"), "kburson", 24)
    response.status = 200
    response.getheader.return_value = "<" + ROOT + '?page=2>; rel="last"'
    with pytest.raises(Hold, match="missing next"):
        list_project_fields(live.rest("fake"), "kburson", 24)
    conn.request.assert_called_with(
        "GET",
        "/users/kburson/projectsV2/24/fields",
        headers={
            "Authorization": "Bearer fake",
            "User-Agent": "aitm-housekeeping",
            "Accept": "application/vnd.github+json",
        },
    )
    final = ROOT + "?per_page=1&page=2"
    response.getheader.side_effect = [
        f'<{final}>; rel="next"',
        f'<{final}>; rel="last", <{ROOT}>; rel="first"',
    ]
    response.read.side_effect = [b'[{"id":22}]', WIRE.encode()]
    assert list_project_fields(live.rest("fake"), "kburson", 24) == [{"id": 22}, *raw]


WIRE = """
[
  {
    "id": 444515137,
    "name": "Disposition",
    "data_type": "single_select",
    "created_at": "2026-11-15T12:33:29Z",
    "updated_at": "2026-11-15T12:33:29Z",
    "node_id": "PVTSSF_lAHOABCEY84Bq1hZzhp-w0E",
    "project_url": "https://api.github.com/users/kburson/projectsV2/24",
    "issue_field_id": 49931193,
    "options": [
      {
        "id": "87423120",
        "name": {
          "raw": "BLOCKED",
          "html": "BLOCKED"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "RED"
      },
      {
        "id": "87423121",
        "name": {
          "raw": "Delivered",
          "html": "Delivered"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "GREEN"
      },
      {
        "id": "87423122",
        "name": {
          "raw": "Discarded",
          "html": "Discarded"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "GRAY"
      },
      {
        "id": "87423123",
        "name": {
          "raw": "Duplicate",
          "html": "Duplicate"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "YELLOW"
      },
      {
        "id": "87423124",
        "name": {
          "raw": "Replaced",
          "html": "Replaced"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "PURPLE"
      },
      {
        "id": "87423125",
        "name": {
          "raw": "Incorporated",
          "html": "Incorporated"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "BLUE"
      },
      {
        "id": "87423126",
        "name": {
          "raw": "Deferred",
          "html": "Deferred"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "PINK"
      }
    ]
  }
]
"""
