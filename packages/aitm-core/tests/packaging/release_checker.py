"""Authenticate a published Core receipt and stage the exact installed-wheel input."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from dataclasses import asdict, dataclass
from functools import wraps
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import BadZipFile, ZipFile

from tools.ci.core_release import (
    COMMIT,
    DIGEST,
    MANIFEST_NAME,
    RELEASE_ROOT,
    REPOSITORY,
    REPOSITORY_ID,
    GitHubReleaseReader,
    Hold,
    _encoded,
    _json,
    _observe,
    _valid_version,
    archive_source,
    identify,
    source_context,
)
from tools.ci.github_transport import GhTransport, GitHubTransportError, run_bounded

from tests.packaging.installed_runner import QualificationError, read_artifact

WORKFLOW = ".github/workflows/core-release.yml"
PUBLISHER = "Publish verified Core release"
PUBLISH_STEP = "Recheck inputs and reconcile the exact release"
UPLOAD_STEP = "Retain the observed release receipt"
RUN = re.compile(
    rf"https://github\.com/{REPOSITORY}/actions/runs/([1-9][0-9]*)/attempts/([1-9][0-9]*)"
)
MAX_RECEIPT = 128 * 1024
LIMITS = {
    "wheel": 8 * 1024 * 1024,
    "requirements.txt": 1024 * 1024,
    MANIFEST_NAME: MAX_RECEIPT,
}
CDN_HOSTS = {"release-assets.githubusercontent.com", "objects.githubusercontent.com"}


class CheckHeld(ValueError):
    """Evidence could not authorize qualification of a published wheel."""


def _require(test, reason):
    if not test:
        raise CheckHeld(reason)


def _checked(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except (Hold, BadZipFile, GitHubTransportError, QualificationError) as error:
            raise CheckHeld(str(error)) from None
        except (
            TypeError,
            KeyError,
            AttributeError,
            UnicodeError,
            json.JSONDecodeError,
        ):
            raise CheckHeld("malformed release evidence") from None

    return wrapper


def _hash(data):
    return sha256(data).hexdigest()


def _positive(value):
    return type(value) is int and value > 0


@dataclass(frozen=True)
class ReleaseManifest:
    version: str
    source: str
    wheel_sha256: str
    run: int
    attempt: int
    artifact_id: int
    receipt_sha256: str

    def __post_init__(self):
        _valid_version(self.version)
        _require(
            isinstance(self.source, str) and COMMIT.fullmatch(self.source),
            "require exact source",
        )
        for value in (self.wheel_sha256, self.receipt_sha256):
            _require(
                isinstance(value, str) and DIGEST.fullmatch(value),
                "require exact SHA-256",
            )
        _require(
            all(
                _positive(value) for value in (self.run, self.attempt, self.artifact_id)
            ),
            "require numeric publishing custody IDs",
        )

    @property
    def title(self):
        return f"Core publish {self.version} {self.source} {self.wheel_sha256}"


def _wheel_name(version):
    return f"aitm_core-{version}-py3-none-any.whl"


@_checked
def load_observed(raw, request, tree):
    _require(len(raw) <= MAX_RECEIPT, "observed receipt exceeds its byte bound")
    receipt = _json(raw)
    _require(_hash(raw) == request.receipt_sha256, "observed receipt SHA-256 differs")
    _require(
        raw == _encoded(receipt)
        and receipt["schema"] == "aitm.core-observed-release/v1",
        "expected a canonical observed-release receipt",
    )
    _require(
        set(receipt)
        == {
            "schema",
            "manifest",
            "release_id",
            "release_url",
            "tag_commit",
            "publishing_run",
            "assets",
        },
        "unexpected observed receipt fields",
    )
    manifest = receipt["manifest"]
    _require(
        set(manifest)
        == {
            "schema",
            "repository",
            "version",
            "source",
            "wheel_sha256",
            "tree",
            "tag",
            "operation",
            "assets",
        },
        "unexpected candidate manifest fields",
    )
    identity = {
        "repository": REPOSITORY,
        "version": request.version,
        "source": request.source,
        "wheel_sha256": request.wheel_sha256,
    }
    tag = f"core-v{request.version}"
    _require(
        all(manifest[k] == v for k, v in identity.items())
        and manifest["tree"] == tree
        and manifest["schema"] == "aitm.core-release/v1"
        and manifest["tag"] == tag
        and manifest["operation"] == _hash(_encoded(identity)),
        "canonical candidate identity differs",
    )
    _require(
        _positive(receipt["release_id"])
        and receipt["tag_commit"] == request.source
        and receipt["release_url"] == f"{RELEASE_ROOT}/tag/{tag}"
        and isinstance(receipt["publishing_run"], str)
        and RUN.fullmatch(receipt["publishing_run"]),
        "observed release or publishing attempt differs",
    )
    wheel = _wheel_name(request.version)
    assets = {}
    ids = set()
    expected = {wheel, "requirements.txt", MANIFEST_NAME}
    for entry in receipt["assets"]:
        name = entry["name"]
        _require(
            name in expected
            and name not in assets
            and entry["id"] not in ids
            and _positive(entry["id"])
            and _positive(entry["size"])
            and entry["size"] <= LIMITS["wheel" if name == wheel else name]
            and DIGEST.fullmatch(entry["sha256"])
            and entry["url"] == f"{RELEASE_ROOT}/download/{tag}/{name}"
            and set(entry) == {"id", "name", "size", "sha256", "url"},
            "invalid or duplicate published asset record",
        )
        ids.add(entry["id"])
        assets[name] = entry
    _require(
        set(assets) == expected
        and set(manifest["assets"]) == expected - {MANIFEST_NAME},
        "published asset roster is incomplete",
    )
    for name, value in manifest["assets"].items():
        _require(
            value == _fingerprint(assets[name]), "candidate and receipt asset disagree"
        )
    encoded_manifest = _encoded(manifest)
    _require(
        _fingerprint(assets[MANIFEST_NAME])
        == {"size": len(encoded_manifest), "sha256": _hash(encoded_manifest)}
        and assets[wheel]["sha256"] == request.wheel_sha256,
        "manifest or wheel approval differs",
    )
    return receipt, assets


def _fingerprint(record):
    return {"size": record["size"], "sha256": record["sha256"]}


def _one(items, label):
    _require(len(items) == 1, f"expected one {label}")
    return items[0]


def _publisher_attempt(provider, request, run, attempt, *, receipt_producer):
    observed = provider.attempt(run, attempt)
    _require(
        observed["id"] == run
        and observed["run_attempt"] == attempt
        and observed["workflow_id"] == provider.workflow_id
        and observed["path"] == WORKFLOW
        and observed["event"] == "workflow_dispatch"
        and observed["display_title"] == request.title
        and observed["head_branch"] == "trunk"
        and observed["repository"]["id"]
        == observed["head_repository"]["id"]
        == REPOSITORY_ID
        and COMMIT.fullmatch(observed["head_sha"])
        and observed["status"] == "completed",
        "publishing attempt coordinates disagree",
    )
    if receipt_producer:
        _require(
            observed["conclusion"] == "success",
            "receipt-producing attempt did not succeed",
        )
    job = _one(
        [
            job
            for job in provider.attempt_jobs(run, attempt, REPOSITORY_ID)
            if job["name"] == PUBLISHER
        ],
        "publisher job",
    )
    _require(
        job["run_id"] == run
        and job["run_attempt"] == attempt
        and job["head_sha"] == observed["head_sha"]
        and job["status"] == "completed",
        "publisher job does not belong to exact attempt",
    )
    step = _one(
        [step for step in job["steps"] if step["name"] == PUBLISH_STEP],
        "release reconciliation step",
    )
    _require(
        step["status"] == "completed"
        and step["conclusion"] in {"success", "failure", "cancelled"}
        and re.fullmatch(
            r"20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ", step.get("started_at") or ""
        ),
        "original publishing attempt never reached reconciliation",
    )
    if receipt_producer:
        upload = _one(
            [step for step in job["steps"] if step["name"] == UPLOAD_STEP],
            "receipt upload step",
        )
        _require(
            step["conclusion"] == upload["conclusion"] == "success"
            and upload["status"] == "completed",
            "receipt upload or reconciliation did not succeed",
        )
    return observed["head_sha"]


def _receipt_archive(provider, request, controller):
    name = f"core-observed-release-{request.attempt}"
    artifact = _one(
        [
            entry
            for entry in provider.run_artifacts(request.run, REPOSITORY_ID)
            if entry["name"] == name or entry["id"] == request.artifact_id
        ],
        "observed receipt artifact",
    )
    limit = MAX_RECEIPT + 4096
    link = artifact["workflow_run"]
    _require(
        artifact["id"] == request.artifact_id
        and artifact["name"] == name
        and artifact["expired"] is False
        and 0 < artifact["size_in_bytes"] <= limit
        and link["repository_id"] == link["head_repository_id"] == REPOSITORY_ID
        and link["id"] == request.run
        and link["head_branch"] == "trunk"
        and link["head_sha"] == controller,
        "observed receipt artifact custody differs",
    )
    raw = provider.artifact_archive(request.artifact_id, limit)
    _require(
        len(raw) == artifact["size_in_bytes"]
        and artifact["digest"] == "sha256:" + _hash(raw),
        "observed receipt archive size or digest differs",
    )
    with ZipFile(BytesIO(raw)) as archive:
        entry = _one(archive.infolist(), "receipt archive member")
        mode = stat.S_IFMT(entry.external_attr >> 16)
        _require(
            entry.filename == "observed-release.json"
            and mode in {0, stat.S_IFREG}
            and not entry.is_dir()
            and entry.file_size <= MAX_RECEIPT,
            "unexpected receipt archive member",
        )
        with archive.open(entry) as contents:
            return contents.read(MAX_RECEIPT + 1)


def _live(provider, receipt, assets):
    release, observed, commit, publishing_run = _observe(
        provider,
        receipt["manifest"],
        {name: _fingerprint(asset) for name, asset in assets.items()},
        receipt["release_id"],
        release_reader=provider.release,
    )
    _require(
        release["draft"] is False
        and release["html_url"] == receipt["release_url"]
        and commit == receipt["tag_commit"]
        and publishing_run == receipt["publishing_run"]
        and observed == assets,
        "live published release does not match the retained receipt",
    )


@_checked
def qualify_published(request, provider, destination, tree, controller):
    """Verify and stage exact published inputs before any installed process runs."""
    receipt_controller = _publisher_attempt(
        provider, request, request.run, request.attempt, receipt_producer=True
    )
    raw = _receipt_archive(provider, request, receipt_controller)
    receipt, assets = load_observed(raw, request, tree)
    original = tuple(map(int, RUN.fullmatch(receipt["publishing_run"]).groups()))
    publishing_controller = _publisher_attempt(
        provider, request, *original, receipt_producer=False
    )
    _live(provider, receipt, assets)
    files = {}
    for name, asset in assets.items():
        content = provider.asset(asset["id"], asset["size"])
        _require(
            len(content) == asset["size"] and _hash(content) == asset["sha256"],
            f"released bytes differ for {name}",
        )
        files[name] = content
    _live(provider, receipt, assets)
    wheel = _wheel_name(request.version)
    files["artifact.json"] = _encoded(
        {
            "source": request.source,
            "wheel": wheel,
            "sha256": request.wheel_sha256,
            "requirements_sha256": assets["requirements.txt"]["sha256"],
        }
    )
    with TemporaryDirectory(prefix="aitm-release-verify-") as folder:
        staged = Path(folder)
        for name, content in files.items():
            (staged / name).write_bytes(content)
        manifest = identify(
            staged, request.version, request.source, tree, request.wheel_sha256
        )
        _require(
            files[MANIFEST_NAME] == _encoded(manifest)
            and receipt["manifest"] == manifest,
            "released manifest or embedded distribution differs",
        )
    result = {
        "schema": "aitm.core-verified-release/v1",
        "request": asdict(request),
        "manifest": manifest,
        "release_id": receipt["release_id"],
        "release_url": receipt["release_url"],
        "publishing_run": receipt["publishing_run"],
        "publisher_controller": publishing_controller,
        "receipt_controller": receipt_controller,
        "observer_controller": controller,
    }
    destination.mkdir(mode=0o700)
    for name, content in files.items():
        (destination / name).write_bytes(content)
    (destination / "verified-release.json").write_bytes(_encoded(result))
    return result


def _asset_response(url, size, token, runner):
    _require(not re.search(r"[\"\\\x00-\x20\x7f]", url), "invalid release download URL")
    config = f'url = "{url}"\n'
    if token is not None:
        config += f'header = "Authorization: Bearer {token}"\nheader = "Accept: application/octet-stream"\n'
    result = runner(
        (
            "/usr/bin/curl",
            "--disable",
            "--silent",
            "--proto",
            "=https",
            "--request",
            "GET",
            "--max-time",
            "60",
            "--dump-header",
            "-",
            "--config",
            "-",
        ),
        body=config.encode(),
        credentials={},
        timeout=65,
        limit=size + 65536,
    )
    header, separator, content = result.stdout.partition(b"\r\n\r\n")
    lines = header.decode("latin-1").splitlines()
    status = (
        re.fullmatch(r"HTTP/\d+(?:\.\d+)? (\d{3})(?: .*)?", lines[0]) if lines else None
    )
    _require(
        result.returncode == 0 and separator and status,
        "unverified GitHub asset response",
    )
    locations = [
        line.partition(":")[2].strip()
        for line in lines[1:]
        if line.partition(":")[0].lower() == "location"
    ]
    return status[1], locations, content


@_checked
def read_asset(asset_id, size, token, *, runner=run_bounded):
    _require(
        _positive(asset_id)
        and _positive(size)
        and size <= LIMITS["wheel"]
        and re.fullmatch(r"[A-Za-z0-9_]+", token),
        "invalid numeric release asset request",
    )
    url = f"https://api.github.com/repos/{REPOSITORY}/releases/assets/{asset_id}"
    status, locations, content = _asset_response(url, size, token, runner)
    if status == "302":
        url = _one(locations, "asset redirect")
        parsed = urlsplit(url)
        _require(
            parsed.scheme == "https"
            and parsed.netloc in CDN_HOSTS
            and parsed.path.startswith("/")
            and not parsed.fragment,
            "refused noncanonical release asset redirect",
        )
        status, locations, content = _asset_response(url, size, None, runner)
    _require(
        status == "200" and not locations and len(content) == size,
        "released asset response status or length differs",
    )
    return content


class ReleaseProvider(GitHubReleaseReader):
    """Only bounded authenticated GETs can supply release evidence."""

    def __init__(self):
        transport = GhTransport.from_cli(REPOSITORY)
        super().__init__(transport)
        workflow = self._read(f"actions/workflows/{WORKFLOW.rsplit('/', 1)[-1]}")
        _require(
            workflow.get("path") == WORKFLOW and workflow.get("id") == 451578880,
            "canonical publisher workflow identity differs",
        )
        self.workflow_id = workflow["id"]

    def _actions_list(self, route, key):
        pages = self._transport.rest_pages(
            f"{route}?per_page=100", repository_id=REPOSITORY_ID
        )
        total = pages[0]["total_count"]
        _require(
            type(total) is int
            and total >= 0
            and all(
                page["total_count"] == total and isinstance(page[key], list)
                for page in pages
            ),
            "inconsistent Actions pagination",
        )
        result = [item for page in pages for item in page[key]]
        _require(len(result) == total, "incomplete Actions evidence")
        return result

    def attempt(self, run, attempt):
        return self._read(f"actions/runs/{run}/attempts/{attempt}")

    def attempt_jobs(self, run, attempt, repository_id):
        _require(repository_id == REPOSITORY_ID, "wrong repository for publisher jobs")
        return self._actions_list(f"actions/runs/{run}/attempts/{attempt}/jobs", "jobs")

    def run_artifacts(self, run, repository_id):
        _require(
            repository_id == REPOSITORY_ID, "wrong repository for receipt artifacts"
        )
        return self._actions_list(f"actions/runs/{run}/artifacts", "artifacts")

    def artifact_archive(self, artifact, limit):
        return self._transport.rest(f"actions/artifacts/{artifact}/zip", max_body=limit)

    def asset(self, asset_id, size):
        return read_asset(asset_id, size, self._transport._credentials["GH_TOKEN"])


def run_consumer(script, args, cwd, reference_laptop):
    """Run only the installed harness in a new configuration environment."""
    uv = shutil.which("uv")
    _require(uv is not None, "uv is unavailable for the installed runner")
    env = {
        key: os.environ[key]
        for key in ("LANG", "LC_ALL", "LC_CTYPE", "SYSTEMROOT")
        if key in os.environ
    }
    if reference_laptop:
        reference = os.environ.get("AITM_C51_LEGACY_REPOSITORY")
        _require(
            sys.platform == "darwin" and reference and Path(reference).is_dir(),
            "the named reference laptop requires the known C51 repository",
        )
        env["AITM_C51_LEGACY_REPOSITORY"] = str(Path(reference).resolve())
    with TemporaryDirectory(prefix="aitm-core-qualification-home-") as folder:
        home = Path(folder)
        env.update(
            {
                "HOME": folder,
                "XDG_CONFIG_HOME": str(home / "config"),
                "GH_CONFIG_DIR": str(home / "gh"),
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_TERMINAL_PROMPT": "0",
                "PATH": os.pathsep.join((str(Path(uv).resolve().parent), os.defpath)),
            }
        )
        try:
            subprocess.run(
                (sys.executable, str(script), *args),
                cwd=cwd,
                env=env,
                check=True,
                timeout=3800,
            )
        except subprocess.SubprocessError:
            raise CheckHeld(
                "the isolated installed qualification did not complete"
            ) from None


@_checked
def request_file(path):
    _require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_RECEIPT,
        "require a bounded independent release manifest request",
    )
    return ReleaseManifest(**_json(path.read_bytes()))


def _hosted_gate(controller):
    if os.environ.get("GITHUB_ACTIONS") == "true":
        _require(
            os.environ.get("GITHUB_REPOSITORY") == REPOSITORY
            and os.environ.get("GITHUB_REPOSITORY_ID") == str(REPOSITORY_ID)
            and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and os.environ.get("GITHUB_REF") == "refs/heads/trunk"
            and os.environ.get("GITHUB_SHA") == controller
            and os.environ.get("GITHUB_WORKFLOW_REF")
            == f"{REPOSITORY}/.github/workflows/core-post-release.yml@refs/heads/trunk",
            "live check requires the canonical trunk workflow",
        )


@_checked
def stage(request, directory, controller):
    _hosted_gate(controller)
    tree, _ = source_context(Path.cwd(), request.source, controller, request.version)
    evidence = qualify_published(
        request, ReleaseProvider(), directory, tree, controller
    )
    print(_hash(_encoded(evidence)))


@_checked
def validate_result(result, host, reference_laptop):
    _require(
        result["schema"] == "aitm.core-released-install/v1"
        and result["host"] == host
        and host in {"linux", "darwin"}
        and (not reference_laptop or host == "darwin"),
        "invalid qualification host",
    )
    installed = result["installed"]
    evidence = result["verified"]
    manifest = evidence["manifest"]
    _require(
        installed["source"] == manifest["source"]
        and installed["wheel_sha256"] == manifest["wheel_sha256"]
        and installed["installed"]["version"] == manifest["version"]
        and installed["platform"]
        .casefold()
        .startswith("macos" if host == "darwin" else "linux")
        and installed["requirements_sha256"]
        == manifest["assets"]["requirements.txt"]["sha256"]
        and DIGEST.fullmatch(installed["suite_manifest_sha256"])
        and DIGEST.fullmatch(installed["harness_sha256"]),
        "installed report identity differs",
    )
    if "profile" in installed:
        # Harnesses that record a profile must run the full installed profile.
        _require(installed["profile"] == "full", "installed report is not full")
        groups = {
            "guarded_contracts",
            "transition",
            "performance",
            "native",
            "installed_cli",
        }
    else:
        # Releases built before profiles did not record the CLI group.
        groups = {"guarded_contracts", "transition", "performance", "native"}
    groups |= {host, "smoke"}
    if reference_laptop:
        groups.add("reference_legacy")
    _require(
        installed["reference_laptop"] is reference_laptop
        and set(installed["suites"]) == groups
        and all(
            isinstance(suite["nodes"], list) and suite["nodes"]
            for suite in installed["suites"].values()
        ),
        "installed report host or required suites differ",
    )
    return result


@_checked
def validate_matrix(reports):
    _require(
        len(reports) == 2
        and {result["host"] for result in reports} == {"linux", "darwin"},
        "require one report per hosted platform",
    )
    for report in reports:
        validate_result(report, report["host"], False)
    first, second = reports
    _require(
        first["verified"] == second["verified"],
        "hosted reports reference a different release or observer",
    )
    for key in ("suite_manifest_sha256", "harness_sha256"):
        _require(
            first["installed"][key] == second["installed"][key],
            "hosted harness identity differs",
        )
    return {
        "schema": "aitm.core-released-matrix/v1",
        "status": "hosted-qualified",
        "verified": first["verified"],
        "reports": {result["host"]: result["installed"] for result in reports},
    }


@_checked
def install_staged(
    request,
    directory,
    output,
    controller,
    expected_staging_hash,
    reference_laptop=False,
):
    _hosted_gate(controller)
    tree, _ = source_context(Path.cwd(), request.source, controller, request.version)
    evidence_raw = (directory / "verified-release.json").read_bytes()
    evidence = _json(evidence_raw)
    _require(
        evidence["schema"] == "aitm.core-verified-release/v1"
        and evidence["request"] == asdict(request)
        and evidence["observer_controller"] == controller
        and _hash(evidence_raw) == expected_staging_hash,
        "staging checkpoint differs",
    )
    manifest = identify(
        directory, request.version, request.source, tree, request.wheel_sha256
    )
    _require(
        manifest == evidence["manifest"]
        and (directory / MANIFEST_NAME).read_bytes() == _encoded(manifest),
        "staged release manifest differs",
    )
    artifact = read_artifact(directory / "artifact.json", source=request.source)
    with TemporaryDirectory(prefix="aitm-core-release-result-") as folder:
        source = Path(folder) / "source"
        archive_source(Path.cwd(), request.source, controller, source, request.version)
        harness = source / "packages/aitm-core/tests/packaging/installed_runner.py"
        _require(
            harness.is_file() and not harness.is_symlink(),
            "exact source harness is unavailable",
        )
        report = Path(folder) / "installed.json"
        args = (
            "qualify",
            "--manifest",
            str(artifact.path.parent / "artifact.json"),
            "--source",
            request.source,
            "--report",
            str(report),
        )
        if reference_laptop:
            args += ("--reference-laptop",)
        run_consumer(harness, args, source, reference_laptop)
        installed = _json(report.read_bytes())
    result = {
        "schema": "aitm.core-released-install/v1",
        "host": sys.platform,
        "verified": evidence,
        "installed": installed,
    }
    validate_result(result, sys.platform, reference_laptop)
    output.write_bytes(_encoded(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("stage", "install"):
        command = commands.add_parser(name)
        command.add_argument("--request", required=True, type=Path)
        command.add_argument("--directory", required=True, type=Path)
        command.add_argument("--controller", required=True)
        if name == "install":
            command.add_argument("--staging-sha256", required=True)
            command.add_argument("--output", required=True, type=Path)
    request_command = commands.add_parser("request")
    request_command.add_argument("--output", required=True, type=Path)
    matrix = commands.add_parser("matrix")
    matrix.add_argument("--root", required=True, type=Path)
    matrix.add_argument("--output", required=True, type=Path)
    matrix.add_argument("--request", required=True, type=Path)
    matrix.add_argument("--controller", required=True)
    args = parser.parse_args()
    try:
        if args.command == "request":
            request = ReleaseManifest(
                os.environ["VERSION"],
                os.environ["SOURCE"],
                os.environ["WHEEL_SHA256"],
                int(os.environ["RECEIPT_RUN"]),
                int(os.environ["RECEIPT_ATTEMPT"]),
                int(os.environ["ARTIFACT_ID"]),
                os.environ["RECEIPT_SHA256"],
            )
            args.output.write_bytes(_encoded(asdict(request)))
        elif args.command == "matrix":
            reports = [
                _json((args.root / f"core-published-{host}/report.json").read_bytes())
                for host in ("linux", "darwin")
            ]
            summary = validate_matrix(reports)
            _hosted_gate(args.controller)
            _require(
                summary["verified"]["request"] == asdict(request_file(args.request))
                and summary["verified"]["observer_controller"] == args.controller,
                "reports do not match this verification request and controller",
            )
            args.output.write_bytes(_encoded(summary))
        else:
            request = request_file(args.request)
            directory = args.directory.resolve()
            if args.command == "stage":
                stage(request, directory, args.controller)
            else:
                install_staged(
                    request,
                    directory,
                    args.output,
                    args.controller,
                    args.staging_sha256,
                )
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, f"Release qualification held: {error}\n")


if __name__ == "__main__":
    main()
