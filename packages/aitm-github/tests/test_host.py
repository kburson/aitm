"""Explicit fake host responses for provider scope and one-shot actions."""

from dataclasses import replace
from types import SimpleNamespace

import pytest
from aitm_core.ext.discovery import discover_installed
from aitm_core.models.config import ExtensionConfig


def test_installed_factories():
    policy = SimpleNamespace(
        config=SimpleNamespace(extensions=ExtensionConfig(enabled=("github",)))
    )
    manifest = discover_installed(policy).extension_status("github").registration
    assert manifest.backlog_factory is not None
    assert manifest.githost_factory is not None
    with pytest.raises(RuntimeError):
        manifest.backlog_factory()


def scope():
    from aitm_github.host import Scope

    return Scope(
        "example/aitm-m2-524-fixture",
        42,
        "project",
        25,
        7,
        tuple(
            (k, k + "-id")
            for k in (
                "Status",
                "Actual",
                "Cost",
                "Actual coverage",
                "Cost coverage",
                "Owner revision",
            )
        ),
    )


class Exchange:
    def __init__(self):
        self.calls = []
        self.repo = dict(
            id=42,
            private=True,
            archived=False,
            full_name=scope().repository,
            default_branch="main",
            permissions={"push": True},
        )
        self.project = dict(
            id="project",
            title=scope().project_title,
            public=False,
            closed=False,
            viewerCanUpdate=True,
            fields=dict(
                pageInfo=dict(hasNextPage=False),
                nodes=[
                    dict(
                        id=id,
                        name=k,
                        dataType="NUMBER"
                        if k in ("Actual", "Cost")
                        else "SINGLE_SELECT"
                        if k == "Status"
                        else "TEXT",
                        options=[dict(id="done", name="Done")],
                    )
                    for k, id in scope().fields
                ],
            ),
        )
        self.handler = None

    def __call__(self, method, path, data):
        self.calls.append((method, path, data))
        if path == "user":
            return {"id": 7}
        if path == "repos/" + scope().repository:
            return self.repo
        if path == "graphql" and "query Configuration" in data["query"]:
            return {"data": {"user": {"projectV2": self.project}}}
        return self.handler(method, path, data)


def test_configuration_and_no_unbound_scope():
    from aitm_github.host import Host, Unavailable

    exchange = Exchange()
    host = Host(scope(), exchange, lambda *_: False)
    assert host.check()["Status"]["options"][0]["id"] == "done"
    for key, value in [("private", False), ("archived", True), ("id", 43)]:
        old = exchange.repo[key]
        exchange.repo[key] = value
        with pytest.raises(Unavailable):
            host.check()
        exchange.repo[key] = old
    exchange.project["fields"]["nodes"][0]["id"] = "wrong"
    with pytest.raises(Unavailable):
        host.check()
    for name in ("kburson/aitm", "kburson/ai-task-manager", "example/../other"):
        with pytest.raises(ValueError):
            replace(scope(), repository=name)


@pytest.mark.parametrize(
    "status,headers,kind,delay",
    [
        (403, {}, "denied", None),
        (403, {"x-ratelimit-remaining": "0"}, "throttled", None),
        (403, {"retry-after": "30"}, "throttled", 30),
        (429, {}, "throttled", 60),
        (503, {}, "unavailable", None),
    ],
)
def test_host_errors_redacted(status, headers, kind, delay):
    from aitm_github.host import Failure, Host, Unavailable

    def unavailable(*args):
        raise Failure(status, headers)

    with pytest.raises(Unavailable) as exc:
        Host(scope(), unavailable, lambda *_: False).check()
    assert (exc.value.reason, exc.value.delay) == (kind, delay)


@pytest.mark.parametrize(
    "change",
    [
        "closed",
        "public",
        "title",
        "viewerCanUpdate",
        "missing",
        "type",
        "partial",
        "duplicate",
    ],
)
def test_project_scope(change):
    from aitm_github.host import Host, Unavailable

    ex = Exchange()
    project = ex.project
    fields = project["fields"]
    if change == "missing":
        fields["nodes"].pop()
    elif change == "duplicate":
        fields["nodes"].append(fields["nodes"][0])
    elif change == "type":
        fields["nodes"][0]["dataType"] = "TEXT"
    elif change == "partial":
        fields["pageInfo"]["hasNextPage"] = True
    else:
        project[change] = False if change == "viewerCanUpdate" else True
    with pytest.raises(Unavailable):
        Host(scope(), ex, lambda *_: False).check()
