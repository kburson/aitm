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
