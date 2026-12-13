"""Exercise the native delivery adapter with both local runtimes available."""

from datetime import UTC, datetime
from importlib import import_module
from json import loads
from pathlib import Path
from sys import executable
from types import SimpleNamespace
from uuid import UUID

import pytest


def native_state(event, sequence, state):
    return SimpleNamespace(
        event=event,
        sequence=sequence,
        timestamp=datetime.fromtimestamp(sequence, UTC).isoformat(),
        state=state,
    )


@pytest.fixture
def delivery_source(monkeypatch):
    root = Path(__file__).resolve().parents[3]
    monkeypatch.syspath_prepend(str(root / "packages/aitm-usage/src"))
    monkeypatch.syspath_prepend(str(root / "tools/ci"))
    return import_module("delivery_actual_source"), import_module(
        "aitm_usage.effort.delivery_capture"
    )


def test_admits_supervised_preparation_before_pickup(tmp_path, delivery_source):
    source, capture = delivery_source
    scope = capture.DeliveryScope(UUID(int=1), 8, UUID(int=2))

    clock = iter((2000, 3000, 11000, 12000, 14000, 20000, 31000))
    recorder = capture.DeliveryRecorder(
        tmp_path / "preparation.db", clock=lambda: next(clock)
    )
    recorder.append(scope, "enrollment", "owner", "enroll", children=[])
    recorder.append(scope, "park", "owner", "phase", phase="ready", source="ready")
    recorder.append(
        scope, "prepare", "owner", "phase", phase="preparation", source="plan"
    )
    result = capture.run_work(
        recorder,
        scope,
        "design-read",
        "owner",
        "tool",
        "planning-read",
        [executable, "-c", "pass"],
    )
    assert result.exit_code == 0
    recorder.append(scope, "pickup", "owner", "phase", phase="active", source="dev")
    recorder.append(scope, "done", "owner", "done", source="done", children=[])
    rows = loads(recorder.bundle(scope))["events"]
    ready = native_state("ready", 3, "ready-for-plan")
    plan = native_state("plan", 10, "plan")
    pickup = native_state("dev", 20, "dev")
    start, end = (row["utc_ms"] for row in rows if row["kind"].startswith("work-"))
    work = (source.Work("design-read", "tool", (start, end)),)

    assert (
        source._verified_start(
            rows, [ready, plan, pickup], pickup, work, owner_since=4000
        )
        == 12000
    )
    with pytest.raises(capture.CaptureFault, match="current non-parking"):
        source._verified_start(rows, [ready, pickup], pickup, work, owner_since=4000)
    with pytest.raises(capture.CaptureFault, match="preparation scope"):
        source._verified_start(
            rows,
            [ready, plan, pickup],
            pickup,
            (source.Work("design-read", "tool", (9000, end)),),
            owner_since=4000,
        )


def test_reopened_receipt_publishes_cumulative_actual(monkeypatch, delivery_source):

    source, capture = delivery_source
    scope = capture.DeliveryScope(UUID(int=1), 8, UUID(int=2))
    files = {}
    preimage = SimpleNamespace(tree="before-tree", revision="before")
    published = SimpleNamespace(tree="published-tree", revision="published")
    repo = SimpleNamespace(
        root="local",
        read_tree=lambda revision: preimage if revision == "before" else published,
        read_blobs=lambda tree, paths: {path: files.get(path) for path in paths},
        has_regular_blob=lambda tree, path: path in files,
        record_origin=lambda tree, path: published,
        parent=lambda commit: preimage.revision,
        is_ancestor=lambda left, right: (left, right) == ("signed-close", "before"),
    )
    installation = SimpleNamespace(
        repository=repo, store=SimpleNamespace(planning_remote="private")
    )
    monkeypatch.setattr(
        source,
        "preflight_policy",
        lambda current: SimpleNamespace(
            views=SimpleNamespace(
                shared=SimpleNamespace(
                    status="verified", valid_tip="published" if files else "before"
                )
            )
        ),
    )
    terminal = SimpleNamespace(
        close_receipt_digest="signed", delivery_proof_digest="proof", event="done"
    )
    basis = SimpleNamespace(
        installation=installation,
        origin="signed-close",
        source_blobs={},
        store="store",
        receipt=SimpleNamespace(digest="provider"),
        inventory=SimpleNamespace(terminal=terminal, journal_sha256="journal"),
    )
    path = source._artifact_path(scope)
    receipt_path = path.removesuffix(".json") + "-qualification.json"

    def publish(scope, code, remote, *, bundle, qualification, **kwargs):
        files.update({path: bundle, receipt_path: qualification})

    monkeypatch.setattr(source, "publish_delivery_qualification", publish)
    project = str(scope.project)
    previous = source.VerifiedCycle(
        source.CloseKey(project, scope.story, "first"), "1", 10, 70
    )
    latest = source.VerifiedCycle(
        source.CloseKey(project, scope.story, "second"), "2", 100, 115
    )
    arguments = basis, scope, (previous, latest), b"bundle", {"count": 3}

    assert source._verify_publication(*arguments, publish=True) == "published"
    initial = files[receipt_path]
    assert loads(initial)["delivery"]["actual_ms"] == 75
    assert loads(initial)["delivery"]["closes"] == ["first", "second"]
    assert source._verify_publication(*arguments, publish=False) == "published"
    assert files[receipt_path] == initial
