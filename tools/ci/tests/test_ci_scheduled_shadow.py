from copy import deepcopy
from datetime import datetime
from hashlib import sha256
from io import BytesIO
from unittest.mock import Mock, call
from zipfile import ZipFile

import ci_scheduled_shadow as shadow
import pytest
from verify_pr import EvidenceGitHub, Hold

SHA = "a" * 40
START = "2026-11-14T03:48:00Z"
RUN = {
    "id": 34,
    "run_number": 4,
    "run_attempt": 2,
    "workflow_id": 12,
    "path": shadow.WORKFLOW,
    "event": "schedule",
    "head_branch": "trunk",
    "head_sha": SHA,
    "repository": {"id": shadow.REPO_ID},
    "head_repository": {"id": shadow.REPO_ID},
    "check_suite_id": 55,
    "status": "completed",
    "conclusion": "success",
    "run_started_at": START,
    "created_at": START,
}
JOB = {
    "id": 72,
    "name": shadow.JOB,
    "run_id": 34,
    "run_attempt": 2,
    "head_sha": SHA,
    "status": "completed",
    "conclusion": "success",
    "started_at": START,
    "completed_at": "2026-11-14T03:50:00Z",
}
APP = {"id": 15368, "slug": "github-actions"}


class Provider(EvidenceGitHub):
    def __init__(self):
        super().__init__(shadow.REPO)
        self.run = deepcopy(RUN)
        self.job = deepcopy(JOB)
        self.branch = SHA
        self.artifacts = []

    def document(self, endpoint):
        if endpoint == "":
            return {
                "id": shadow.REPO_ID,
                "full_name": shadow.REPO,
                "default_branch": "trunk",
            }
        if endpoint == "branches/trunk":
            return {"name": "trunk", "protected": True, "commit": {"sha": self.branch}}
        if endpoint == "actions/workflows/scheduled-full-shadow.yml":
            return {"id": 12, "path": shadow.WORKFLOW, "state": "active"}
        if endpoint == "actions/runs/34/attempts/2":
            return self.run
        if endpoint == "check-suites/55":
            return {
                "id": 55,
                "head_sha": SHA,
                "head_branch": "trunk",
                "app": APP,
                "status": self.run["status"],
                "conclusion": self.run["conclusion"],
            }
        if endpoint == "check-runs/72":
            return {**self.job, "check_suite": {"id": 55}, "app": APP}
        raise AssertionError(endpoint)

    def _pages(self, _, key, repository_id):
        assert repository_id == shadow.REPO_ID
        return {
            "workflow_runs": [self.run],
            "jobs": [self.job],
            "artifacts": self.artifacts,
        }[key]


def test_missing_artifact_cannot_claim_green():
    assert observe(Provider())["status"] == "incomplete"


def test_authenticated_failure_survives_missing_artifact():
    provider = Provider()
    provider.run["conclusion"] = provider.job["conclusion"] = "failure"
    result = observe(provider)
    assert result["status"] == "red"
    assert result["failed_job"] == 72


def test_delayed_or_stale_attempt_does_not_claim_green():
    provider = Provider()
    assert observe(provider, expected=(34, 1))["status"] == "stale"
    provider.branch = "b" * 40
    assert observe(provider)["status"] == "stale"


def test_foreign_event_cannot_enter_schedule_route():
    provider = Provider()
    provider.run["event"] = "workflow_dispatch"
    with pytest.raises(Hold, match="scheduled run identity"):
        observe(provider)


def test_same_attempt_binding_and_green_requires_complete_receipt(monkeypatch):
    provider = Provider()
    monkeypatch.setattr(
        shadow,
        "verify_artifact",
        lambda *args: {"id": 3, "digest": "sha256:" + "a" * 64},
    )
    assert observe(provider)["status"] == "green"
    provider.job["run_attempt"] = 1
    assert observe(provider)["status"] == "incomplete"


def test_artifact_verifies_exact_controls_in_trusted_checkout(tmp_path, monkeypatch):
    checkout = tmp_path / "trusted"
    monkeypatch.setattr(
        shadow, "__file__", str(checkout / "tools/ci/ci_scheduled_shadow.py")
    )
    monkeypatch.chdir(tmp_path)
    controls = {path: f"{index:040x}" for index, path in enumerate(shadow.CONTROLS, 1)}
    local = {path: path.encode() + b"\n" for path in controls}
    policy_path = "tools/ci/policy.json"
    local[policy_path] = b'{ "expected": "trusted policy" }\n'
    remote = {identity: local[path] for path, identity in controls.items()}
    filesystem = Mock()
    filesystem.read.side_effect = lambda path: local[
        path.relative_to(checkout).as_posix()
    ]
    monkeypatch.setattr(shadow, "filesystem", filesystem)
    verify = Mock(return_value={"fixture": 1})
    monkeypatch.setattr(shadow, "verify_document", verify)
    provider = Mock(spec=EvidenceGitHub)
    tree = "b" * 40
    provider.git_commit.return_value = {"tree": {"sha": tree}}
    provider.git_tree_entries.return_value = {
        path: {"type": "blob", "mode": "100644", "sha": identity}
        for path, identity in controls.items()
    }
    provider.git_blob.side_effect = remote.__getitem__
    item = {
        "id": 3,
        "name": "aitm-scheduled-shadow-a2",
        "expired": False,
        "created_at": START,
        "workflow_run": {
            "id": RUN["id"],
            "head_branch": "trunk",
            "head_sha": SHA,
            "repository_id": shadow.REPO_ID,
            "head_repository_id": shadow.REPO_ID,
        },
    }
    provider.run_artifacts.return_value = [item]

    def set_archive(receipt):
        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("receipt.json", receipt)
        raw = stream.getvalue()
        item.update(size_in_bytes=len(raw), digest="sha256:" + sha256(raw).hexdigest())
        provider.artifact_archive.return_value = raw

    set_archive(b'{"fixture":"receipt"}')
    assert shadow.verify_artifact(provider, RUN, JOB) == {
        "id": 3,
        "digest": item["digest"],
        "tree": tree,
        "controls": controls,
        "counts": {"fixture": 1},
    }
    assert filesystem.read.call_args_list == [
        *(call(checkout / path) for path in controls),
        call(checkout / policy_path),
    ]
    verify.assert_called_once_with(
        {"fixture": "receipt"}, RUN, {"expected": "trusted policy"}
    )

    verify.reset_mock()
    filesystem.read.reset_mock()
    local[shadow.WORKFLOW] += b"changed"
    with pytest.raises(Hold, match="control disagrees"):
        shadow.verify_artifact(provider, RUN, JOB)
    filesystem.read.assert_called_once_with(checkout / shadow.WORKFLOW)
    verify.assert_not_called()

    filesystem.read.reset_mock()
    set_archive(b'{"fixture":"one","fixture":"duplicate"}')
    with pytest.raises(Hold, match="duplicate"):
        shadow.verify_artifact(provider, RUN, JOB)
    filesystem.read.assert_not_called()
    verify.assert_not_called()


def test_emit_writes_exact_compact_receipt_after_all_inputs_decode(
    tmp_path, monkeypatch, capsys
):
    for name, value in {
        "GITHUB_REPOSITORY_ID": "42",
        "GITHUB_EVENT_NAME": "schedule",
        "GITHUB_SHA": SHA,
        "GITHUB_RUN_ID": "34",
        "GITHUB_RUN_ATTEMPT": "2",
        "GITHUB_REF": "refs/heads/trunk",
    }.items():
        monkeypatch.setenv(name, value)
    (tmp_path / "product-collection.json").write_bytes(b'{ "fixture": 1 }\n')
    (tmp_path / "product-execution.json").write_bytes(b'{"fixture":2}\n')
    (tmp_path / "helpers-collection.json").write_bytes(b'{"fixture":3}\n')
    helper = tmp_path / "helpers-execution.json"
    helper.write_bytes(b'{"fixture":"\\u00e9"}\n')
    filesystem = Mock(wraps=shadow.ScheduledShadowFilesystem())
    monkeypatch.setattr(shadow, "filesystem", filesystem)
    receipt = tmp_path / "receipt.json"
    expected = (
        b'{"schema":"aitm.ci-scheduled-shadow/v1","binding":{"repository_id":42,'
        b'"event":"schedule","sha":"'
        + SHA.encode()
        + b'","run_id":34,"attempt":2,"ref":"refs/heads/trunk"},"profiles":{'
        b'"product":{"collection":{"fixture":1},"execution":{"fixture":2}},'
        b'"helpers":{"collection":{"fixture":3},"execution":{"fixture":"\\u00e9"}}}}\n'
    )
    assert shadow.main(["--emit", str(tmp_path)]) == 0
    assert receipt.read_bytes() == expected
    assert filesystem.read.call_args_list == [
        call(tmp_path / "product-collection.json"),
        call(tmp_path / "product-execution.json"),
        call(tmp_path / "helpers-collection.json"),
        call(helper),
    ]
    filesystem.write_receipt.assert_called_once()

    helper.write_bytes(b'{"fixture":4,"fixture":5}')
    assert shadow.main(["--emit", str(tmp_path)]) == 2
    assert "duplicate JSON object member" in capsys.readouterr().err
    assert receipt.read_bytes() == expected
    filesystem.write_receipt.assert_called_once()


def test_pending_run_cannot_claim_green():
    provider = Provider()
    provider.run.update(status="in_progress", conclusion=None)
    provider.job.update(status="queued", conclusion=None)
    assert observe(provider)["status"] == "pending"


def test_collection_and_phase_outcomes_must_match():
    node = "tests/test_fixture.py::test_one"
    report = {
        "schema": "aitm.pytest-evidence/v1",
        "exit_code": 0,
        "deselected": [],
        "collected": [node],
        "reports": [
            {"nodeid": node, "when": phase, "outcome": "passed", "wasxfail": False}
            for phase in ("setup", "call", "teardown")
        ],
    }
    collected = {**report, "reports": []}
    assert shadow.profile(collected, report, {}) == {node: "passed"}
    with pytest.raises(Hold, match="inventory"):
        shadow.profile({**collected, "collected": []}, report, {})
    with pytest.raises(Hold, match="outcomes"):
        shadow.profile(collected, {**report, "reports": report["reports"][:-1]}, {})


def observe(provider, **kwargs):
    return shadow.inspect(provider, now=datetime.fromisoformat(START), **kwargs)


def test_old_rerun_cannot_supply_missed_current_slot():
    provider = Provider()
    provider.run["created_at"] = "2026-11-13T03:00:00Z"
    assert (
        shadow.inspect(provider, now=datetime.fromisoformat("2026-11-14T04:33:00Z"))[
            "status"
        ]
        == "incomplete"
    )


def test_scheduled_shadow_warning_and_explicit_infrastructure_recovery(
    tmp_path, monkeypatch
):
    from ci_incident import DirectorySink, Store
    from ci_recovery import acknowledge, confirm_infrastructure, reconcile

    provider = Provider()
    missing = shadow.incident_observation(observe(provider))
    store = Store(tmp_path / "shadow.db", "shadow")
    assert store.observe(missing) == "warning"
    sink = DirectorySink(tmp_path / "operator")
    assert store.deliver(sink) == 1
    assert "Pause ordinary trunk work" in next(sink.directory.glob("*.md")).read_text()
    confirm_infrastructure(
        store,
        1,
        "shadow-operator",
        "Timed artifact recovery",
        now=datetime.fromisoformat("2026-11-14T03:57:00Z"),
    )
    provider.run["run_attempt"] = provider.job["run_attempt"] = 3
    provider.run["run_started_at"] = provider.job["started_at"] = "2026-11-14T03:59:00Z"
    provider.job["completed_at"] = "2026-11-14T04:01:00Z"
    document = provider.document
    monkeypatch.setattr(
        provider,
        "document",
        lambda path: document(path.replace("/attempts/3", "/attempts/2")),
    )
    monkeypatch.setattr(
        shadow,
        "verify_artifact",
        lambda *args: {"id": 3, "digest": "sha256:" + "a" * 64},
    )
    green = shadow.incident_observation(observe(provider))
    token = reconcile(store, 1, green)
    assert token and store.status()["incident"]["active"]
    assert acknowledge(store, 1, "shadow-operator", token, green)
    assert not store.status()["incident"]["active"]


def test_diagnostic_dispatch_cannot_feed_scheduled_incident(monkeypatch):
    provider = Provider()
    provider.run["event"] = "workflow_dispatch"
    monkeypatch.setattr(shadow, "verify_artifact", lambda *args: {"id": 3})
    diagnostic = observe(provider, event="workflow_dispatch")
    assert diagnostic["status"] == "green"
    with pytest.raises(Hold, match="unavailable"):
        shadow.incident_observation(diagnostic)


def test_older_run_on_previous_sha_does_not_hide_missed_slot():
    provider = Provider()
    provider.branch = "b" * 40
    provider.run["created_at"] = "2026-11-13T03:48:00Z"
    after_grace = datetime.fromisoformat("2026-11-14T04:33:00Z")
    assert shadow.inspect(provider, now=after_grace)["status"] == "incomplete"


def test_unregistered_job_can_still_be_pending(monkeypatch):
    provider = Provider()
    provider.run.update(status="queued", conclusion=None)
    monkeypatch.setattr(provider, "attempt_jobs", lambda *_identity: [])
    assert observe(provider)["status"] == "pending"


def test_canonical_creation_drift_during_readback_prevents_green(monkeypatch):
    provider = Provider()
    reads = iter(("2026-11-14T03:48:00Z", "2026-11-14T03:49:00Z"))

    def drift(_workflow, _repo, **_filters):
        return [{**provider.run, "created_at": next(reads)}]

    monkeypatch.setattr(provider, "workflow_runs", drift)
    monkeypatch.setattr(shadow, "verify_artifact", lambda *args: {"id": 3})
    assert observe(provider)["status"] == "stale"


def test_timely_active_run_past_slot_grace_remains_pending():
    provider = Provider()
    provider.run.update(status="in_progress", conclusion=None)
    provider.job.update(status="in_progress", conclusion=None)
    now = datetime.fromisoformat("2026-11-14T04:33:00Z")
    assert shadow.inspect(provider, now=now)["status"] == "pending"
