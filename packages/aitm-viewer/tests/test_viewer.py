import json
from http.client import HTTPConnection
from threading import Thread

import pytest
from typer.testing import CliRunner

from aitm_viewer import cli, extension
from aitm_viewer.demo import demo
from aitm_viewer.history import events
from aitm_viewer.server import handler, server


@pytest.mark.parametrize(
    "path,host,origin,allowed",
    [
        ("/SECRET/", "127.0.0.1:47", None, True),
        ("/SECRET/data.json", "127.0.0.1:47", "http://127.0.0.1:47", True),
        ("/SECRET/data.json", "127.0.0.1:47", "null", False),
        ("/SECRET/data.json", "127.0.0.1:47", "https://elsewhere", False),
        ("/SECRET/data.json", "localhost:47", None, False),
        ("/SECRET/../data.json", "127.0.0.1:47", None, False),
        ("/SECRET/data.json?other", "127.0.0.1:47", None, False),
        ("/", "127.0.0.1:47", None, False),
    ],
)
def test_routes(path, host, origin, allowed):
    matches = handler(
        "SECRET", 47, {"": ("text/html", b""), "data.json": ("application/json", b"")}
    )
    assert matches.admit(path, [host], [origin] if origin else []) is allowed
    assert not matches.admit(path, [host, host], [])


def test_loopback():
    with server({"status": "ready"}, {"": ("text/html", b"hello")}) as service:
        assert service.server_address[0] == "127.0.0.1"
        worker = Thread(target=service.serve_forever, daemon=True)
        worker.start()
        try:
            for method in ("GET", "PUT", "DELETE", "POST", "PATCH"):
                connection = HTTPConnection(*service.server_address, timeout=2)
                connection.request(
                    method, service.RequestHandlerClass.prefix + "data.json"
                )
                response = connection.getresponse()
                if method == "GET":
                    assert response.status == 200
                    assert json.loads(response.read()) == {"status": "ready"}
                    assert response.getheader("Cache-Control") == "no-store"
                    assert response.getheader("Referrer-Policy") == "no-referrer"
                    assert "frame-ancestors 'none'" in response.getheader(
                        "Content-Security-Policy"
                    )
                    assert not response.getheader("Access-Control-Allow-Origin")
                else:
                    assert response.status >= 400
                connection.close()
        finally:
            service.shutdown()
            worker.join()


def test_cli(monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "serve", lambda data, launch: calls.append((data, launch)))
    app = extension().cli_factory()
    runner = CliRunner()
    assert runner.invoke(app, ["--demo"]).exit_code == 0
    assert calls == [(demo(), False)]
    assert runner.invoke(app, ["--demo", "--approve", "1=Private"]).exit_code != 0
    assert runner.invoke(app, ["--open"]).exit_code == 0
    assert calls[-1][0]["status"] == "unavailable" and calls[-1][1]


def test_demo_visibility():
    data = demo()
    epic, done, partial, *other = data["stories"]
    assert epic["discuss"].endswith(data["tree"] + ".'")
    assert all(doc["commit"] == data["commit"] for doc in epic["evidence"])
    assert len(epic["evidence"]) == 6
    assert done["metrics"]["owner_wait"]["value"] == 0
    assert any(e["kind"] == "rework" for e in done["events"])
    assert partial["metrics"]["actual"]["coverage"] == "partial"
    assert any(s["held"] and not s["metrics"] and not s["discuss"] for s in other)


def test_initial_event():
    event = dict(
        v=1,
        id="PRIVATE",
        ts="2026-09-10T01:00:00+00:00",
        type="core.story.graduated",
        story=1,
        actor={"kind": "agent", "session": "PRIVATE"},
        operation_id="PRIVATE",
        sequence=1,
        prior_log_digest="a" * 64,
        data=dict(
            kind="story",
            source_kind="draft",
            source_id="PRIVATE",
            source_digest="a" * 64,
            issue="PRIVATE",
            initial_state=dict(
                workflow_id="fixture",
                revision="a" * 64,
                state_id="dev",
                label="PRIVATE",
            ),
        ),
    )
    raw = json.dumps(event).encode()
    assert events(raw, 1, "dev") == [
        dict(at="2026-09-10T01:00:00Z", state="dev", kind="initial")
    ]
    assert events(raw, 2, "dev") == []
    assert events(raw, 1, "done") == []
    assert events(raw + b"\n" + raw, 1, "dev") == []
    assert events(None, 1, "dev") == []
    assert events(b"invalid", 1, "dev") == []
    dev = event["data"]["initial_state"]
    review = dict(dev, state_id="review")
    edge = dict(
        id="next",
        workflow_id="fixture",
        revision="a" * 64,
        source="dev",
        target="review",
        kind="normal",
    )
    change = dict(
        event,
        sequence=2,
        ts="2026-09-10T02:00:00+00:00",
        type="core.state.changed",
        data={"from": dev, "to": review, "edge": edge, "mode": "enforce"},
    )

    def project_change():
        return events(raw + b"\n" + json.dumps(change).encode(), 1, "review")

    assert project_change()[-1] == dict(
        at="2026-09-10T02:00:00Z", state="review", kind="normal"
    )
    change["ts"] = "2026-09-10T00:00:00+00:00"
    assert project_change() == []
    change["ts"] = event["ts"]
    change["data"]["from"] = review
    assert project_change() == []


def test_demo_documents_are_scoped_to_the_approved_artifacts():
    evidence = demo()["stories"][0]["evidence"]
    assert {entry["kind"] for entry in evidence if entry.get("document")} == {
        "design",
        "plan",
    }
    assert all(entry.get("document") != entry["summary"] for entry in evidence)


def test_installed_core_route_requires_explicit_enablement(monkeypatch):
    from types import SimpleNamespace as NS
    from aitm_core.cli.app import build_cli
    from aitm_core.models.common import LocalOutcome
    from aitm_core.store.fetch import Freshness

    extensions = NS(enabled=())
    stage = NS(
        outcome=LocalOutcome.COMPLETED,
        policy=NS(config=NS(extensions=extensions)),
        views=NS(code_freshness=Freshness.FRESH),
    )
    monkeypatch.setattr(
        "aitm_core.setup.init._active_installation", lambda repo: (object(), None)
    )
    monkeypatch.setattr(
        "aitm_core.services.preflight_policy", lambda installation: stage
    )
    served = []
    monkeypatch.setattr(cli, "serve", lambda data, launch: served.append(data["mode"]))
    runner = CliRunner()
    app = build_cli()
    assert runner.invoke(app, ["viewer", "--demo"]).exit_code != 0
    assert not served
    extensions.enabled = ("viewer",)
    result = runner.invoke(app, ["viewer", "--demo"])
    assert result.exit_code == 0, (result.output, result.exception)
    assert served == ["demo"]
