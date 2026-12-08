import base64
import json
import sys
from copy import deepcopy
from hashlib import sha1, sha256
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit
from zipfile import ZipFile

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ci_advisory as ci  # noqa: E402
import ci_incident as incident  # noqa: E402
from github_transport import GhTransport, ProcessOutput  # noqa: E402
from verify_pr import EvidenceGitHub, Hold  # noqa: E402

SHA = "a" * 40
START = "2026-11-13T09:00:00Z"
END = "2026-11-13T09:01:00Z"
RUN = {
    "id": 50,
    "run_number": 10,
    "run_attempt": 2,
    "workflow_id": ci.WORKFLOW_ID,
    "path": ci.WORKFLOW,
    "head_branch": ci.TARGET,
    "head_sha": SHA,
    "repository": {"id": ci.REPOSITORY_ID},
    "head_repository": {"id": ci.REPOSITORY_ID},
    "event": "push",
    "check_suite_id": 51,
    "created_at": START,
    "updated_at": END,
    "run_started_at": START,
    "status": "completed",
    "conclusion": "success",
}
APP = {"id": 15368, "slug": "github-actions"}
SUITE = {
    "id": 51,
    "app": APP,
    "head_sha": SHA,
    "head_branch": ci.TARGET,
    "status": "completed",
    "conclusion": "success",
}


class Provider(EvidenceGitHub):
    def __init__(self):
        super().__init__(ci.REPO)
        self.latest = deepcopy(RUN)
        self.attempt_record = deepcopy(RUN)
        self.jobs = [
            {
                "name": name,
                "id": number,
                "run_id": 50,
                "run_attempt": 2,
                "head_sha": SHA,
                "started_at": START,
                "completed_at": END,
                "status": "completed",
                "conclusion": "success",
            }
            for number, name in enumerate(sorted(ci.REQUIRED), 101)
        ]
        self.suite = deepcopy(SUITE)
        self.branch_sha = SHA
        self.branch_reads = 0
        self.change_on_readback = False
        self.check_overrides = {}

    def _client(self):
        pytest.fail("policy test must supply its provider documents")

    def document(self, endpoint):
        if endpoint == "":
            return {"id": ci.REPOSITORY_ID, "full_name": ci.REPO}
        if endpoint == "branches/trunk":
            self.branch_reads += 1
            sha = (
                "b" * 40
                if self.change_on_readback and self.branch_reads > 1
                else self.branch_sha
            )
            return {"name": "trunk", "protected": True, "commit": {"sha": sha}}
        if endpoint == "actions/workflows/ci.yml":
            return {"id": ci.WORKFLOW_ID, "path": ci.WORKFLOW, "state": "active"}
        if endpoint == "actions/runs/50/attempts/2":
            return self.attempt_record
        if endpoint == "check-suites/51":
            return self.suite
        if endpoint.startswith("check-runs/"):
            number = int(endpoint.split("/")[-1])
            job = next(job for job in self.jobs if job["id"] == number)
            return {
                **job,
                "check_suite": {"id": 51},
                "app": APP,
                **self.check_overrides.get(number, {}),
            }
        raise AssertionError(endpoint)

    def _pages(self, endpoint, key, repository_id):
        assert repository_id == ci.REPOSITORY_ID
        if key == "workflow_runs":
            assert f"head_sha={SHA}" in endpoint
            return [self.latest]
        if key == "jobs":
            return self.jobs
        if key == "artifacts":
            return []
        raise AssertionError(endpoint)


@pytest.fixture
def provider(monkeypatch):
    fake = Provider()
    monkeypatch.setattr(
        ci,
        "verify_push_artifact",
        lambda *_: {"id": 300, "digest": "sha256:" + "b" * 64},
    )
    return fake


def test_green_requires_exact_current_attempt(provider):
    actual = ci.observe(provider, expected=(50, 2))
    assert actual["status"] == "green"
    assert actual["run_id"] == 50 and actual["attempt"] == 2
    assert set(actual["jobs"]) == ci.REQUIRED
    assert actual["artifact"]["id"] == 300
    assert provider.branch_reads == 2


@pytest.mark.parametrize("expected", [(49, 2), (50, 1)])
def test_delayed_attempt_is_stale(provider, expected):
    assert ci.observe(provider, expected=expected)["status"] == "stale"


def test_moving_trunk_invalidates_green(provider):
    provider.change_on_readback = True
    assert ci.observe(provider)["status"] == "stale"


def test_pending_does_not_look_like_green(provider):
    for record in (provider.latest, provider.attempt_record, provider.suite):
        record.update(status="in_progress", conclusion=None)
    assert ci.observe(provider)["status"] == "pending"


def test_authenticated_failure_survives_missing_job_and_artifact(provider, monkeypatch):
    provider.jobs = [job for job in provider.jobs if job["name"] != "quality"]
    next(job for job in provider.jobs if job["name"] == "python")["conclusion"] = (
        "failure"
    )

    def missing(*_):
        raise Hold("python artifact unavailable")

    monkeypatch.setattr(ci, "verify_push_artifact", missing)
    actual = ci.observe(provider)
    assert actual["status"] == "red"
    assert actual["failures"] == ["python:failure"]
    assert "quality:missing-or-duplicate" in actual["gaps"]


def test_green_jobs_without_artifact_is_incomplete(provider, monkeypatch):
    def missing(*_):
        raise Hold("python artifact unavailable")

    monkeypatch.setattr(ci, "verify_push_artifact", missing)
    actual = ci.observe(provider)
    assert actual["status"] == "incomplete"
    assert actual["gaps"] == ["python artifact unavailable"]


def test_unbound_check_cannot_supply_failure(provider):
    job = provider.jobs[0]
    job["conclusion"] = "failure"
    provider.check_overrides[job["id"]] = {"check_suite": {"id": 999}}
    actual = ci.observe(provider)
    assert actual["status"] == "incomplete"
    assert actual["failures"] == []


@pytest.mark.parametrize(
    "field,value", [("head_branch", "planning"), ("workflow_id", 999)]
)
def test_wrong_run_identity_holds(provider, field, value):
    provider.latest[field] = value
    with pytest.raises(Hold, match="canonical run"):
        ci.observe(provider)


def archive(members):
    data = BytesIO()
    with ZipFile(data, "w") as output:
        for name, content in members.items():
            output.writestr(name, content)
    return data.getvalue()


def test_archive_reader_requires_exact_members():
    members = {name: json.dumps({"value": name}) for name in ci.ARTIFACT_MEMBERS}
    data = archive(members)
    assert set(ci.read_push_archive(data)) == ci.ARTIFACT_MEMBERS - {
        "product-junit.xml"
    }
    members["../extra.json"] = "{}"
    with pytest.raises(Hold, match="archive members"):
        ci.read_push_archive(archive(members))


def test_artifact_digest_and_attempt_binding(monkeypatch):
    provider = Provider()
    payload = b"wrong"
    name = "aitm-ci-python-a2"
    item = {
        "name": name,
        "id": 7,
        "expired": False,
        "size_in_bytes": len(payload),
        "digest": "sha256:" + sha256(b"other").hexdigest(),
        "created_at": END,
        "workflow_run": {
            "id": 50,
            "repository_id": ci.REPOSITORY_ID,
            "head_repository_id": ci.REPOSITORY_ID,
            "head_branch": ci.TARGET,
            "head_sha": SHA,
        },
    }
    monkeypatch.setattr(provider, "_pages", lambda *_: [item])
    monkeypatch.setattr(provider, "artifact_archive", lambda *_: payload)
    jobs = {"python": {"started_at": START}, "collect-evidence": {"completed_at": END}}
    with pytest.raises(Hold, match="archive digest"):
        ci.verify_push_artifact(provider, RUN, jobs)
    item["name"] = "aitm-ci-python-a1"
    with pytest.raises(Hold, match="current attempt"):
        ci.verify_push_artifact(provider, RUN, jobs)


@pytest.mark.parametrize("failed", [True, False])
def test_readback_failure_retains_authenticated_observation(provider, failed):
    if failed:
        provider.jobs[0]["conclusion"] = "failure"
    document = provider.document

    def lost_readback(endpoint):
        if endpoint == "branches/trunk" and provider.branch_reads == 1:
            raise Hold("branch read unavailable")
        return document(endpoint)

    provider.document = lost_readback
    actual = ci.observe(provider)
    assert actual["status"] == ("red" if failed else "incomplete")
    assert actual["current_verified"] is False
    assert actual["failures"] == (
        [f"{provider.jobs[0]['name']}:failure"] if failed else []
    )
    assert actual["jobs"][provider.jobs[0]["name"]] == provider.jobs[0]["id"]


def test_exact_attempt_endpoint_change_prevents_green(provider):
    document = provider.document

    def changed_attempt(endpoint):
        row = document(endpoint)
        if endpoint == "actions/runs/50/attempts/2" and provider.branch_reads == 2:
            return {**row, "status": "in_progress", "conclusion": None}
        return row

    provider.document = changed_attempt
    actual = ci.observe(provider)
    assert actual["status"] == "stale"
    assert actual["current_verified"] is False


def test_malformed_sibling_keeps_red(provider):
    provider.jobs[0]["conclusion"] = "failure"
    provider.jobs += [None, {"name": "quality", "id": [5]}]
    actual = ci.observe(provider, shadow=True)
    assert actual["provenance"] == "shadow"
    assert actual["status"] == "red"
    assert actual["failures"] == [f"{provider.jobs[0]['name']}:failure"]
    assert "invalid push job record" in actual["gaps"]


def test_rerun_record_can_be_created_after_its_start(provider):
    provider.attempt_record["created_at"] = "2026-11-13T09:00:01Z"
    assert ci.observe(provider)["status"] == "green"


def test_empty_run_observation_reverifies_live_sha(provider, monkeypatch):
    monkeypatch.setattr(provider, "_pages", lambda *_: [])
    observed = ci.observe(provider)
    assert observed["status"] == "pending"
    assert observed["current_verified"] is True
    assert "run_id" not in observed


@pytest.fixture
def live_replay(monkeypatch):
    """Replay the provider at the real transport boundary, without a subprocess."""
    provider = Provider()
    policy = json.loads((Path(__file__).parents[1] / "policy.json").read_bytes())
    tree = "d" * 40
    product = ["src/aitm_usage/state.py"]
    documents = {f"git/commits/{SHA}": {"sha": SHA, "tree": {"sha": tree}}}
    entries = [{"path": f"packages/aitm-usage/{product[0]}"}]
    root = Path(__file__).resolve().parents[3]
    local_controls = {}
    for path in (ci.WORKFLOW, "tools/ci/python_gate.py", "tools/ci/policy.json"):
        raw = (root / path).read_bytes()
        local_controls[Path(path)] = raw
        oid = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        documents[f"git/blobs/{oid}"] = {
            "sha": oid,
            "encoding": "base64",
            "content": base64.b64encode(raw).decode("ascii"),
            "size": len(raw),
        }
        entries.append({"path": path, "type": "blob", "mode": "100644", "sha": oid})
    documents[f"git/trees/{tree}"] = {"sha": tree, "truncated": False, "tree": entries}

    def coverage(files):
        return {
            "files": {
                name: {"summary": {"covered_lines": 9, "num_statements": 10}}
                for name in files
            }
        }

    children = [
        {"label": label, "pid": pid, "returncode": 0}
        for pid, label in enumerate(policy["required_children"], 101)
    ]
    members = {
        "capability.json": {
            "os": "Linux",
            "runtime": "3.13.9",
            "runner": "ubuntu-24.04",
            "image": "ubuntu24:20261118.1",
        },
        "children.json": {
            "schema": "aitm.ci-child-evidence/v1",
            "children": [{**child, "covered_lines": 1} for child in children],
        },
        "helper-coverage.json": coverage(policy["helpers"]),
        "product-coverage.json": coverage(product),
        "product-inventory.json": product,
        "pytest.json": {
            "schema": "aitm.pytest-evidence/v1",
            "exit_code": 0,
            "collected": policy["required_tests"],
            "deselected": [],
            "reports": [
                {"nodeid": node, "when": phase, "outcome": "passed", "wasxfail": False}
                for node in policy["required_tests"]
                for phase in ("setup", "call", "teardown")
            ],
            "children": children,
        },
        "timings.json": {},
        "wheel.json": {"digest": "c" * 64},
    }
    payload = archive(
        {"product-junit.xml": "<testsuite/>"}
        | {name: json.dumps(value) for name, value in members.items()}
    )
    metadata = {
        "name": "aitm-ci-python-a2",
        "id": 7,
        "expired": False,
        "size_in_bytes": len(payload),
        "digest": "sha256:" + sha256(payload).hexdigest(),
        "created_at": END,
        "workflow_run": {
            "id": 50,
            "repository_id": ci.REPOSITORY_ID,
            "head_repository_id": ci.REPOSITORY_ID,
            "head_branch": ci.TARGET,
            "head_sha": SHA,
        },
    }
    run_path = f"actions/workflows/{ci.WORKFLOW_ID}/runs"
    archive_path = "actions/artifacts/7/zip"
    routes = []
    response_options = {"truncate": False, "control_reads": []}

    class Checkout:
        def read_regular(self, checkout, relative):
            assert checkout == root
            response_options["control_reads"].append(relative)
            if relative != Path("tools/ci/policy.json"):
                return local_controls[relative]
            value = response_options.get("local_policy", local_controls[relative])
            if isinstance(value, OSError):
                raise value
            return value

    monkeypatch.setattr(ci, "_FILESYSTEM", Checkout())

    def runner(argv, *, body, credentials, timeout, limit):
        assert argv[:-1] == (
            "/fixture/gh",
            "api",
            "--hostname",
            "github.com",
            "--include",
            "--method",
            "GET",
            "--",
        )
        assert credentials["GH_TOKEN"] == "fixture-token"
        assert body is None and timeout > 0
        route = urlsplit(argv[-1])
        suffix = route.path.removeprefix(f"repos/{ci.REPO}")
        assert suffix != route.path
        path = suffix.lstrip("/")
        query = dict(parse_qsl(route.query))
        routes.append((path, query.get("page")))
        headers = b""
        if path == run_path:
            page = query.pop("page", None)
            assert query == {
                "branch": ci.TARGET,
                "event": "push",
                "head_sha": SHA,
                "per_page": "100",
            }
            if page == "2":
                runs = [provider.latest]
            else:
                assert page is None
                runs = [{**provider.latest, "id": 49, "run_number": 9}]
                if not response_options["truncate"]:
                    headers = (
                        f"Link: <https://api.github.com/repositories/{ci.REPOSITORY_ID}/"
                        f'{run_path}?{route.query}&page=2>; rel="next"\r\n'
                    ).encode()
            value = {"total_count": 2, "workflow_runs": runs}
        elif path == "actions/runs/50/attempts/2/jobs":
            assert query == {"per_page": "100"}
            value = {"total_count": len(provider.jobs), "jobs": provider.jobs}
        elif path == "actions/runs/50/artifacts":
            assert query == {"per_page": "100"}
            value = {"total_count": 1, "artifacts": [metadata]}
        elif path == archive_path:
            assert limit == ci.MAX_ARCHIVE + 65536
            return ProcessOutput(0, b"HTTP/2 200\r\n\r\n" + payload)
        elif path in documents:
            value = documents[path]
        else:
            value = provider.document(path)
        return ProcessOutput(
            0, b"HTTP/2 200\r\n" + headers + b"\r\n" + json.dumps(value).encode()
        )

    def transport(repository, **kwargs):
        assert repository == ci.REPO and kwargs["max_bytes"] >= ci.MAX_ARCHIVE
        return GhTransport(
            "/fixture/gh", repository, "fixture-token", runner=runner, **kwargs
        )

    monkeypatch.setattr(GhTransport, "from_cli", staticmethod(transport))
    return routes, response_options, metadata["digest"]


def test_live_advisory_replays_typed_rest(live_replay, capsys):
    routes, options, archive_digest = live_replay
    assert ci.main(["--expect", "50", "2"]) == 0
    outcome = json.loads(capsys.readouterr().out)
    assert outcome["status"] == "green"
    assert outcome["current_verified"] and outcome["provenance"] == "live"
    assert outcome["artifact"]["digest"] == archive_digest
    assert outcome["artifact"]["policy_result"]["passed"]
    assert routes.count((f"actions/workflows/{ci.WORKFLOW_ID}/runs", "2")) == 2
    assert routes.count(("actions/artifacts/7/zip", None)) == 1
    assert options["control_reads"] == [
        Path(ci.WORKFLOW),
        Path("tools/ci/python_gate.py"),
        Path("tools/ci/policy.json"),
    ]


@pytest.mark.parametrize(
    ("local_policy", "gap"),
    [
        pytest.param(
            b"different bytes",
            "trusted push control differs from checkout",
            id="mismatch",
        ),
        pytest.param(
            OSError("unsafe local file"), "invalid push artifact evidence", id="refusal"
        ),
    ],
)
def test_live_advisory_rejects_unverified_checkout(live_replay, local_policy, gap):
    _, options, _ = live_replay
    options["local_policy"] = local_policy
    outcome = ci.observe_live(expected=(50, 2))
    assert outcome["current_verified"] and outcome["status"] == "incomplete"
    assert outcome["artifact"] is None
    assert outcome["gaps"] == [gap]


def test_live_incident_persists_typed_rest_provenance(live_replay, tmp_path, capsys):
    routes, _, _ = live_replay
    database = tmp_path / "warnings.db"
    assert incident.main(["--database", str(database), "observe"]) == 0
    assert json.loads(capsys.readouterr().out) == {"decision": "green"}
    store = incident.Store(database, "live")
    assert store.status()["latest"]["key"]["sha"] == SHA
    assert ("actions/artifacts/7/zip", None) in routes


def test_live_advisory_refuses_incomplete_typed_pagination(live_replay, capsys):
    routes, options, _ = live_replay
    options["truncate"] = True
    assert ci.main([]) == 2
    result = capsys.readouterr()
    assert not result.out and "incomplete workflow_runs pagination" in result.err
    assert len(routes) == 4
