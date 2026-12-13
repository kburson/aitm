"""Test release evidence and the publisher against a disposable provider."""

import json
from hashlib import sha256
from zipfile import ZipFile

import pytest
from tools.ci.core_release import Hold, identify, reconcile, write_manifest

SOURCE = "a" * 40
TREE = "b" * 40
WHEEL = "aitm_core-0.1.0-py3-none-any.whl"
RUN = "https://github.com/kburson/aitm/actions/runs/123/attempts/1"


def candidate(directory, *, version="0.1.0"):
    wheel = directory / WHEEL
    with ZipFile(wheel, "w") as archive:
        archive.writestr(
            "aitm_core-0.1.0.dist-info/METADATA",
            f"Metadata-Version: 2.4\nName: aitm-core\nVersion: {version}\n",
        )
    recipe = directory / "requirements.txt"
    recipe.write_bytes(b"packaging==26.2 --hash=sha256:example\n")
    record = {
        "source": SOURCE,
        "wheel": WHEEL,
        "sha256": sha256(wheel.read_bytes()).hexdigest(),
        "requirements_sha256": sha256(recipe.read_bytes()).hexdigest(),
    }
    (directory / "artifact.json").write_text(json.dumps(record))
    return record["sha256"]


def test_identity_is_deterministic_and_checks_approved_hash(tmp_path):
    digest = candidate(tmp_path)
    manifest = identify(tmp_path, "0.1.0", SOURCE, TREE, digest)
    assert manifest == identify(tmp_path, "0.1.0", SOURCE, TREE, None)
    assert manifest["source"] == SOURCE
    assert manifest["tree"] == TREE
    assert manifest["tag"] == "core-v0.1.0"
    assert manifest["assets"][WHEEL]["sha256"] == digest
    with pytest.raises(Hold, match="approved"):
        identify(tmp_path, "0.1.0", SOURCE, TREE, "c" * 64)


@pytest.mark.parametrize(
    "change", ["wheel", "recipe", "unsafe", "duplicate", "metadata"]
)
def test_identity_holds_invalid_artifact(tmp_path, change):
    digest = candidate(tmp_path, version="0.2.0" if change == "metadata" else "0.1.0")
    manifest = tmp_path / "artifact.json"
    if change == "wheel":
        (tmp_path / WHEEL).write_bytes(b"changed")
    elif change == "recipe":
        (tmp_path / "requirements.txt").write_bytes(b"changed")
    elif change == "unsafe":
        manifest.write_text(manifest.read_text().replace(WHEEL, f"../{WHEEL}"))
    elif change == "duplicate":
        manifest.write_text(
            manifest.read_text().replace('{"source"', '{"source": 0, "source"')
        )
    with pytest.raises(Hold):
        identify(tmp_path, "0.1.0", SOURCE, TREE, digest)


class Provider:
    def __init__(self, *, uncertain=None):
        self.commit = None
        self.release = None
        self.uploaded = {}
        self.writes = []
        self.uncertain = uncertain

    def tag(self, tag):
        return self.commit

    def find(self, tag):
        return self.release

    def assets(self, release_id):
        assert release_id == 17
        return list(self.uploaded.values())

    def check_uncertainty(self, write):
        if self.uncertain == write:
            raise Hold("uncertain response")

    def create(self, tag, source, body):
        self.writes.append("create")
        self.release = {
            "id": 17,
            "tag_name": tag,
            "target_commitish": source,
            "draft": True,
            "prerelease": False,
            "body": body,
            "html_url": f"https://github.com/kburson/aitm/releases/tag/{tag}",
        }
        self.check_uncertainty("create")
        return 17

    def upload(self, release_id, path):
        assert release_id == 17
        self.writes.append(path.name)
        asset_id = len(self.uploaded) + 31
        self.uploaded[path.name] = {
            "id": asset_id,
            "url": f"https://api.github.com/repos/kburson/aitm/releases/assets/{asset_id}",
            "name": path.name,
            "size": path.stat().st_size,
            "digest": "sha256:" + sha256(path.read_bytes()).hexdigest(),
            "state": "uploaded",
            "browser_download_url": f"https://github.com/kburson/aitm/releases/download/untagged-fixture/{path.name}",
        }
        self.check_uncertainty(path.name)
        return self.uploaded[path.name]["id"]

    def finish(self, release_id, body):
        assert release_id == 17
        self.writes.append("finish")
        self.release.update(draft=False, body=body)
        self.commit = SOURCE
        for asset in self.uploaded.values():
            asset["browser_download_url"] = asset["browser_download_url"].replace(
                "/untagged-fixture/", f"/{self.release['tag_name']}/"
            )
        self.check_uncertainty("finish")


@pytest.fixture
def prepared(tmp_path):
    manifest = identify(tmp_path, "0.1.0", SOURCE, TREE, candidate(tmp_path))
    write_manifest(tmp_path, manifest)
    return tmp_path, manifest


def test_fresh_publish_and_replay_use_exact_assets(prepared):
    directory, manifest = prepared
    provider = Provider()
    result = reconcile(manifest, directory, provider, RUN)
    assert result["release_id"] == 17
    assert result["tag_commit"] == SOURCE
    assert result["publishing_run"] == RUN
    assert result["manifest"] == manifest
    assert {asset["name"] for asset in result["assets"]} == {
        WHEEL,
        "requirements.txt",
        "release-manifest.json",
    }
    writes = provider.writes.copy()
    assert reconcile(manifest, directory, provider, RUN.replace("123", "124")) == result
    assert provider.writes == writes


def test_published_replay_requires_observed_tagged_download_url(prepared):
    directory, manifest = prepared
    provider = Provider()
    reconcile(manifest, directory, provider, RUN)
    writes = provider.writes.copy()
    provider.uploaded[WHEEL]["browser_download_url"] = provider.uploaded[WHEEL]["url"]
    with pytest.raises(Hold, match="verified bytes"):
        reconcile(manifest, directory, provider, RUN)
    assert provider.writes == writes


@pytest.mark.parametrize(
    "uncertain",
    ["create", WHEEL, "requirements.txt", "release-manifest.json", "finish"],
)
def test_uncertainty_stops_writes_and_subsequent_observation_recovers(
    prepared, uncertain
):
    directory, manifest = prepared
    provider = Provider(uncertain=uncertain)
    with pytest.raises(Hold, match="uncertain"):
        reconcile(manifest, directory, provider, RUN)
    assert provider.writes[-1] == uncertain
    provider.uncertain = None
    assert reconcile(manifest, directory, provider, RUN)["release_id"] == 17
    assert provider.writes.count(uncertain) == 1


@pytest.mark.parametrize(
    "conflict",
    [
        "tag",
        "release",
        "target",
        "unknown-asset",
        "digest",
        "asset-id-url",
        "changed-bytes",
    ],
)
def test_conflict_holds_before_any_additional_write(prepared, conflict):
    directory, manifest = prepared
    provider = Provider(uncertain=WHEEL)
    with pytest.raises(Hold):
        reconcile(manifest, directory, provider, RUN)
    provider.uncertain = None
    if conflict == "tag":
        provider.commit = "c" * 40
    elif conflict == "release":
        provider.release["body"] = "another operation"
    elif conflict == "target":
        provider.release["target_commitish"] = "trunk"
    elif conflict == "unknown-asset":
        provider.uploaded[WHEEL]["name"] = "unexpected"
    elif conflict == "digest":
        provider.uploaded[WHEEL]["digest"] = None
    elif conflict == "asset-id-url":
        provider.uploaded[WHEEL]["url"] = (
            "https://api.github.com/repos/other/repo/releases/assets/31"
        )
    elif conflict == "changed-bytes":
        (directory / "requirements.txt").write_bytes(b"changed")
    writes = provider.writes.copy()
    with pytest.raises(Hold):
        reconcile(manifest, directory, provider, RUN)
    assert provider.writes == writes


def test_archive_uses_requested_ancestor_instead_of_controller(tmp_path):
    import subprocess

    from tools.ci.core_release import archive_source

    repository = tmp_path / "repo"
    repository.mkdir()

    def git(*args):
        return subprocess.check_output(
            ("/usr/bin/git", *args), cwd=repository, text=True
        ).strip()

    git("init", "-q")
    git("config", "user.name", "Core fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    project = repository / "packages/aitm-core/pyproject.toml"
    project.parent.mkdir(parents=True)
    project.write_text('[project]\nname="aitm-core"\nversion="0.1.0"\n')
    git("add", ".")
    git("commit", "-qm", "Source")
    source = git("rev-parse", "HEAD")
    project.write_text('[project]\nname="aitm-core"\nversion="0.2.0"\n')
    git("commit", "-qam", "Controller")
    controller = git("rev-parse", "HEAD")

    destination = tmp_path / "archive"
    assert archive_source(repository, source, controller, destination, "0.1.0") == (
        git("rev-parse", f"{source}^{{tree}}"),
        "0.1.0",
    )
    assert (
        (destination / project.relative_to(repository))
        .read_text()
        .endswith('version="0.1.0"\n')
    )
    assert not (destination / ".git").exists()
    with pytest.raises(Hold):
        archive_source(repository, "c" * 40, controller, tmp_path / "missing", None)
    git("checkout", "--quiet", "--detach", source)
    with pytest.raises(Hold):
        archive_source(repository, controller, source, tmp_path / "unrelated", None)


def test_workflow_gates_credential_and_transfers_candidate():
    from pathlib import Path

    from ruamel.yaml import YAML

    workflow = (
        Path(__file__).resolve().parents[4] / ".github/workflows/core-release.yml"
    )
    config = YAML(typ="safe").load(workflow)
    assert set(config["on"]) == {"pull_request", "workflow_dispatch"}
    assert config["on"]["workflow_dispatch"]["inputs"]["publish"]["default"] is False
    assert config["permissions"] == {}
    candidate, publish = (config["jobs"][name] for name in ("candidate", "publish"))
    assert candidate["permissions"] == {"contents": "read"}
    assert "pull_request.head.repo.full_name == github.repository" in candidate["if"]
    assert all("GH_TOKEN" not in step.get("env", {}) for step in candidate["steps"])
    assert publish["needs"] == "candidate"
    assert publish["permissions"] == {"contents": "write"}
    assert publish["concurrency"]["cancel-in-progress"] is False
    assert "inputs.version" in publish["concurrency"]["group"]
    assert all(
        gate in publish["if"]
        for gate in (
            "workflow_dispatch",
            "inputs.publish",
            "refs/heads/trunk",
            "kburson/aitm",
            "1450406435",
        )
    )
    assert any(
        step.get("uses", "").startswith("actions/download-artifact@")
        for step in publish["steps"]
    )
    assert config["run-name"].count("inputs.expected_sha256") == 1


def test_publish_rejects_noncanonical_harness_before_connecting(monkeypatch):
    from tools.ci.core_release import _workflow_provider

    for variable, value in {
        "GITHUB_ACTIONS": "true",
        "GITHUB_REPOSITORY": "kburson/aitm",
        "GITHUB_REPOSITORY_ID": "1450406435",
        "GITHUB_EVENT_NAME": "pull_request",
        "GITHUB_REF": "refs/heads/trunk",
        "GITHUB_SHA": SOURCE,
        "GITHUB_WORKFLOW_REF": "kburson/aitm/.github/workflows/core-release.yml@refs/heads/trunk",
    }.items():
        monkeypatch.setenv(variable, value)
    with pytest.raises(Hold, match="canonical"):
        _workflow_provider(SOURCE, "a" * 64)
    monkeypatch.setenv("GITHUB_EVENT_NAME", "workflow_dispatch")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/codex/fixture")
    with pytest.raises(Hold, match="canonical"):
        _workflow_provider(SOURCE, "a" * 64)
