"""Disposable exact-release verification fixtures."""

from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile

import pytest
from tools.ci.core_release import (
    REPOSITORY,
    REPOSITORY_ID,
    _encoded,
    _markers,
    identify,
)

from tests.packaging.release_checker import (
    CheckHeld,
    ReleaseManifest,
    load_observed,
    qualify_published,
)

SOURCE = "a" * 40
TREE = "b" * 40
CONTROLLER = "c" * 40
PUBLISHING_CONTROLLER = "d" * 40
WHEEL = "aitm_core-0.1.0-py3-none-any.whl"


def digest(data):
    return sha256(data).hexdigest()


def run_url(run, attempt=1):
    return f"https://github.com/{REPOSITORY}/actions/runs/{run}/attempts/{attempt}"


class Provider:
    workflow_id = 451578880

    def __init__(self, manifest, assets):
        self.manifest = manifest
        self.blobs = {key: payload for key, payload in assets.items()}
        self.rows = [
            {
                "id": number,
                "name": name,
                "size": len(payload),
                "sha256": digest(payload),
                "url": f"https://github.com/{REPOSITORY}/releases/download/{manifest['tag']}/{name}",
            }
            for number, (name, payload) in enumerate(assets.items(), 25)
        ]
        self.release_record = {
            "id": 17,
            "tag_name": manifest["tag"],
            "draft": False,
            "prerelease": False,
            "body": _markers(manifest, run_url(91)),
            "html_url": f"https://github.com/{REPOSITORY}/releases/tag/{manifest['tag']}",
        }
        self.target = SOURCE
        self.attempts = {
            run: {
                "id": run,
                "run_attempt": 1,
                "workflow_id": 451578880,
                "path": ".github/workflows/core-release.yml",
                "event": "workflow_dispatch",
                "display_title": f"Core publish 0.1.0 {SOURCE} {manifest['wheel_sha256']}",
                "head_branch": "trunk",
                "head_sha": PUBLISHING_CONTROLLER if run == 91 else CONTROLLER,
                "status": "completed",
                "conclusion": conclusion,
                "repository": {"id": REPOSITORY_ID},
                "head_repository": {"id": REPOSITORY_ID},
            }
            for run, conclusion in ((91, "failure"), (92, "success"))
        }
        self.jobs = {
            run: [
                {
                    "name": "Publish verified Core release",
                    "run_id": run,
                    "run_attempt": 1,
                    "head_sha": self.attempts[run]["head_sha"],
                    "status": "completed",
                    "steps": [
                        {
                            "name": "Recheck inputs and reconcile the exact release",
                            "status": "completed",
                            "started_at": "2026-12-12T19:15:01Z",
                            "conclusion": "success" if run == 92 else "failure",
                        },
                        {
                            "name": "Retain the observed release receipt",
                            "status": "completed",
                            "conclusion": "success" if run == 92 else "skipped",
                        },
                    ],
                }
            ]
            for run in (91, 92)
        }
        receipt = {
            "schema": "aitm.core-observed-release/v1",
            "manifest": manifest,
            "release_id": 17,
            "release_url": self.release_record["html_url"],
            "tag_commit": SOURCE,
            "publishing_run": run_url(91),
            "assets": self.rows,
        }
        self.receipt = _encoded(receipt)
        output = BytesIO()
        with ZipFile(output, "w") as archive:
            archive.writestr("observed-release.json", self.receipt)
        self.archive = output.getvalue()
        self.artifact = {
            "id": 110,
            "name": "core-observed-release-1",
            "expired": False,
            "size_in_bytes": len(self.archive),
            "digest": "sha256:" + digest(self.archive),
            "workflow_run": {
                "id": 92,
                "head_branch": "trunk",
                "head_sha": CONTROLLER,
                "repository_id": REPOSITORY_ID,
                "head_repository_id": REPOSITORY_ID,
            },
        }

    def attempt(self, run, attempt):
        assert attempt == 1
        return self.attempts[run]

    def attempt_jobs(self, run, attempt, repository_id):
        assert attempt == 1 and repository_id == REPOSITORY_ID
        return self.jobs[run]

    def run_artifacts(self, run, repository_id):
        assert run == 92 and repository_id == REPOSITORY_ID
        return [self.artifact]

    def artifact_archive(self, artifact, limit):
        assert artifact == 110 and limit >= len(self.archive)
        return self.archive

    def release(self, release_id):
        assert release_id == 17
        return self.release_record

    def tag(self, tag):
        return self.target

    def assets(self, release_id):
        assert release_id == 17
        return [
            {
                "id": row["id"],
                "url": f"https://api.github.com/repos/{REPOSITORY}/releases/assets/{row['id']}",
                "name": row["name"],
                "state": "uploaded",
                "size": row["size"],
                "browser_download_url": row["url"],
                "digest": "sha256:" + row["sha256"],
            }
            for row in self.rows
        ]

    def asset(self, asset_id, size):
        name = next(row["name"] for row in self.rows if row["id"] == asset_id)
        return self.blobs[name]


@pytest.fixture
def published(tmp_path):
    with ZipFile(tmp_path / WHEEL, "w") as archive:
        archive.writestr(
            "aitm_core-0.1.0.dist-info/METADATA",
            "Metadata-Version: 2.4\nName: aitm-core\nVersion: 0.1.0\n",
        )
    wheel = (tmp_path / WHEEL).read_bytes()
    recipe = b"packaging==26.2 --hash=sha256:fixture\n"
    (tmp_path / "requirements.txt").write_bytes(recipe)
    (tmp_path / "artifact.json").write_bytes(
        _encoded(
            {
                "source": SOURCE,
                "wheel": WHEEL,
                "sha256": digest(wheel),
                "requirements_sha256": digest(recipe),
            }
        )
    )
    manifest = identify(tmp_path, "0.1.0", SOURCE, TREE, digest(wheel))
    provider = Provider(
        manifest,
        {
            WHEEL: wheel,
            "requirements.txt": recipe,
            "release-manifest.json": _encoded(manifest),
        },
    )
    request = ReleaseManifest(
        "0.1.0", SOURCE, digest(wheel), 92, 1, 110, digest(provider.receipt)
    )
    return request, provider


def test_exact_published_replay_from_failure(published, tmp_path):
    request, provider = published
    result = qualify_published(request, provider, tmp_path / "stage", TREE, CONTROLLER)
    assert result["release_id"] == 17
    assert result["publishing_run"] == run_url(91)
    assert result["publisher_controller"] == PUBLISHING_CONTROLLER
    assert result["receipt_controller"] == CONTROLLER
    assert result["request"]["artifact_id"] == 110
    assert (tmp_path / "stage" / WHEEL).read_bytes() == provider.blobs[WHEEL]


@pytest.mark.parametrize(
    "fault",
    [
        "draft",
        "tag",
        "roster",
        "recipe",
        "bad-head",
        "prior-attempt",
        "expired",
        "producer-failed",
        "publish-skipped",
        "tamper-archive",
    ],
)
def test_refuses_incomplete_evidence(published, tmp_path, fault):
    request, provider = published
    if fault == "draft":
        provider.release_record["draft"] = True
        provider.release_record["target_commitish"] = SOURCE
    elif fault == "tag":
        provider.target = "d" * 40
    elif fault == "roster":
        provider.rows.pop()
    elif fault == "recipe":
        provider.blobs["requirements.txt"] += b"bad"
    elif fault == "bad-head":
        provider.artifact["workflow_run"]["head_sha"] = SOURCE
    elif fault == "prior-attempt":
        provider.artifact["name"] = "core-observed-release-2"
    elif fault == "expired":
        provider.artifact["expired"] = True
    elif fault == "producer-failed":
        provider.attempts[92]["conclusion"] = "failure"
    elif fault == "publish-skipped":
        provider.jobs[91][0]["steps"][0]["conclusion"] = "skipped"
    elif fault == "tamper-archive":
        provider.archive = b"bad" + provider.archive
    with pytest.raises(CheckHeld):
        qualify_published(request, provider, tmp_path / "stage", TREE, CONTROLLER)
    assert not (tmp_path / "stage" / WHEEL).exists()


@pytest.mark.parametrize("run", [91, 92])
def test_publisher_job_binds_individual_attempt_controller(published, tmp_path, run):
    request, provider = published
    provider.jobs[run][0]["head_sha"] = SOURCE
    with pytest.raises(
        CheckHeld, match="publisher job does not belong to exact attempt"
    ):
        qualify_published(request, provider, tmp_path / "stage", TREE, CONTROLLER)
    assert not (tmp_path / "stage").exists()


def test_receipt_rejects_duplicate_fields(published):
    request, provider = published
    doubled = b'{"schema":0,' + provider.receipt[1:]
    with pytest.raises(CheckHeld, match="duplicate"):
        load_observed(doubled, request, TREE)


@pytest.mark.parametrize(
    "mode", ["direct", "redirect", "wrong-host", "short", "oversize", "401"]
)
def test_numeric_download_binds_size_and_strips_authentication(mode):
    from tools.ci.github_transport import ProcessOutput

    from tests.packaging.release_checker import read_asset

    calls = []
    secret = "fixture_read_token"

    def runner(argv, *, body, credentials, timeout, limit):
        assert secret not in repr(argv)
        assert not credentials and timeout <= 90 and limit < 100000
        calls.append(body)
        if len(calls) == 2:
            assert b"Authorization" not in body
            return ProcessOutput(0, b"HTTP/2 200\r\n\r\nwheel")
        responses = {
            "direct": b"HTTP/2 200\r\n\r\nwheel",
            "redirect": b"HTTP/2 302\r\nlocation: https://release-assets.githubusercontent.com/asset?sig=1\r\n\r\n",
            "wrong-host": b"HTTP/2 302\r\nlocation: https://other.example/asset\r\n\r\n",
            "short": b"HTTP/2 200\r\n\r\nx",
            "oversize": b"HTTP/2 200\r\n\r\nwheel-extra",
            "401": b"HTTP/2 401\r\n\r\nwheel",
        }
        assert b"Authorization: Bearer fixture_read_token" in body
        assert b"https://api.github.com/repos/kburson/aitm/releases/assets/25" in body
        return ProcessOutput(0, responses[mode])

    if mode in {"direct", "redirect"}:
        assert read_asset(25, 5, secret, runner=runner) == b"wheel"
        assert len(calls) == (2 if mode == "redirect" else 1)
    else:
        with pytest.raises(CheckHeld):
            read_asset(25, 5, secret, runner=runner)
        assert len(calls) == 1


def test_installed_process_reaches_only_isolated_configuration(tmp_path, monkeypatch):
    from tests.packaging.release_checker import run_consumer

    original = tmp_path / "owner"
    original.mkdir()
    for variable in (
        "GH_TOKEN",
        "GITHUB_TOKEN",
        "GH_ENTERPRISE_TOKEN",
        "SSH_AUTH_SOCK",
        "GIT_CONFIG_COUNT",
        "PYTHONPATH",
    ):
        monkeypatch.setenv(variable, "sentinel-secret")
    for variable in ("HOME", "GH_CONFIG_DIR", "XDG_CONFIG_HOME", "GIT_CONFIG_GLOBAL"):
        monkeypatch.setenv(variable, str(original))
    script = tmp_path / "probe.py"
    script.write_text(
        "import os\nfrom pathlib import Path\n"
        "assert all('sentinel-secret' not in value for value in os.environ.values())\n"
        "assert 'owner' not in os.environ['HOME']\n"
        "assert Path(os.environ['GH_CONFIG_DIR']).parent == Path(os.environ['HOME'])\n"
        "assert os.environ['GIT_CONFIG_GLOBAL'] == '/dev/null'\n"
    )
    run_consumer(script, (), tmp_path, False)


def test_reports_reject_same_bytes_from_other_receipt(published, tmp_path):
    from copy import deepcopy

    from tests.packaging.release_checker import validate_matrix

    request, provider = published
    evidence = qualify_published(
        request, provider, tmp_path / "stage", TREE, CONTROLLER
    )

    def for_host(host):
        return {
            "schema": "aitm.core-released-install/v1",
            "verified": deepcopy(evidence),
            "host": host,
            "installed": {
                "reference_laptop": False,
                "platform": "macOS-fixture" if host == "darwin" else "Linux-fixture",
                "installed": {"version": request.version},
                "source": request.source,
                "wheel_sha256": request.wheel_sha256,
                "requirements_sha256": provider.manifest["assets"]["requirements.txt"][
                    "sha256"
                ],
                "suite_manifest_sha256": "e" * 64,
                "harness_sha256": "f" * 64,
                "suites": {
                    name: {"nodes": ["test::witness"]}
                    for name in (
                        "guarded_contracts",
                        "transition",
                        "performance",
                        "native",
                        host,
                        "smoke",
                    )
                },
            },
        }

    first, second = for_host("linux"), for_host("darwin")
    assert validate_matrix([first, second])["status"] == "hosted-qualified"
    for report in (first, second):
        suites = report["installed"]["suites"]
        suites["installed_cli"] = suites.pop("native")
        report["installed"]["profile"] = "full"
    assert validate_matrix([first, second])["status"] == "hosted-qualified"
    second["installed"]["profile"] = "pr"
    with pytest.raises(CheckHeld, match="not full"):
        validate_matrix([first, second])
    first, second = for_host("linux"), for_host("darwin")
    second["verified"]["request"]["artifact_id"] += 1
    with pytest.raises(CheckHeld, match="different release"):
        validate_matrix([first, second])
    second = for_host("darwin")
    second["installed"]["reference_laptop"] = True
    with pytest.raises(CheckHeld, match="host or required suites"):
        validate_matrix([first, second])


def test_checker_workflow_read_only_and_opt_in():
    from pathlib import Path

    from ruamel.yaml import YAML

    checkout = Path(__file__).resolve().parents[4]
    workflow = YAML(typ="safe").load(
        checkout / ".github/workflows/core-post-release.yml"
    )
    assert workflow["permissions"] == {}
    assert set(workflow["on"]) == {"pull_request", "workflow_dispatch"}
    for job in workflow["jobs"].values():
        assert all(value == "read" for value in job["permissions"].values())
    job = workflow["jobs"]["host"]
    assert "workflow_dispatch" in job["if"] and "refs/heads/trunk" in job["if"]
    assert {entry["host"] for entry in job["strategy"]["matrix"]["include"]} == {
        "linux",
        "darwin",
    }
    assert [
        step["name"] for step in job["steps"] if "GH_TOKEN" in step.get("env", {})
    ] == ["Authenticate and stage the exact published release"]


def test_explicit_reference_invocation_binds_approval_and_stage(
    published, tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from tests.packaging import test_published_release as entry

    approval, provider = published
    path = tmp_path / "request.json"
    path.write_bytes(_encoded(approval.__dict__))
    output = tmp_path / "report.json"
    options = {
        "--release-manifest": str(path),
        "--release-report": str(output),
        "--release-controller": CONTROLLER,
        "--release-reference-laptop": True,
    }

    def stage_fixture(request, directory, controller):
        assert request == approval and controller == CONTROLLER
        qualify_published(request, provider, directory, TREE, controller)

    def install_fixture(
        request, directory, destination, controller, staging, *, reference_laptop
    ):
        assert request == approval and controller == CONTROLLER
        assert reference_laptop is True
        assert staging == digest((directory / "verified-release.json").read_bytes())
        destination.write_text("reference invocation reached")

    monkeypatch.setattr(entry, "stage", stage_fixture)
    monkeypatch.setattr(entry, "install_staged", install_fixture)
    entry.test_exact_published_core(
        SimpleNamespace(config=SimpleNamespace(getoption=options.__getitem__)), tmp_path
    )
    assert output.read_text() == "reference invocation reached"
