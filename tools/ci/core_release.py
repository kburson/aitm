"""Prepare an exact Core release candidate and reconcile an authorized release."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tarfile
import time
import tomllib
from email.parser import BytesParser
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryFile
from urllib.parse import quote, urlencode
from zipfile import BadZipFile, ZipFile

from packaging.utils import (
    InvalidWheelFilename,
    canonicalize_name,
    parse_wheel_filename,
)
from packaging.version import InvalidVersion, Version

from tools.ci.github_transport import GhTransport, GitHubTransportError, run_bounded

REPOSITORY = "kburson/aitm"
REPOSITORY_ID = 1450406435
RELEASE_ROOT = f"https://github.com/{REPOSITORY}/releases"
RUN_URL = re.compile(
    rf"https://github\.com/{REPOSITORY}/actions/runs/[1-9][0-9]*/attempts/[1-9][0-9]*"
)
COMMIT = re.compile(r"[a-f0-9]{40}")
DIGEST = re.compile(r"[a-f0-9]{64}")
MANIFEST_NAME = "release-manifest.json"


class Hold(ValueError):
    """Release evidence is invalid or a provider result needs reconciliation."""


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Hold(f"duplicate JSON field {key!r}")
        result[key] = value
    return result


def _json(data):
    return json.loads(data, object_pairs_hook=_unique)


def _encoded(data):
    return (
        json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    ).encode()


def _file(directory, name):
    path = directory / name
    if path.is_symlink() or not path.is_file():
        raise Hold(f"expected a regular candidate file named {name}")
    return path


def _fingerprint(path):
    with path.open("rb") as payload:
        return {
            "size": os.fstat(payload.fileno()).st_size,
            "sha256": file_digest(payload, "sha256").hexdigest(),
        }


def _valid_version(version):
    try:
        parsed = Version(version)
    except (TypeError, InvalidVersion):
        raise Hold("expected a canonical public Core version") from None
    if str(parsed) != version or parsed.local is not None or parsed.epoch:
        raise Hold("expected a canonical public Core version")
    return parsed


def _wheel_version(wheel, version):
    try:
        name, parsed_version, build, tags = parse_wheel_filename(wheel.name)
        if (
            name != "aitm-core"
            or parsed_version != version
            or build
            or wheel.name != f"aitm_core-{version}-py3-none-any.whl"
            or {str(tag) for tag in tags} != {"py3-none-any"}
        ):
            raise Hold("expected a universal Core wheel with the authorized filename")
        metadata_path = f"aitm_core-{version}.dist-info/METADATA"
        with ZipFile(wheel) as archive:
            metadata = [
                item
                for item in archive.infolist()
                if item.filename.endswith(".dist-info/METADATA")
            ]
            if (
                len(metadata) != 1
                or metadata[0].filename != metadata_path
                or metadata[0].file_size > 1024 * 1024
            ):
                raise Hold("expected unique Core wheel distribution metadata")
            headers = BytesParser().parsebytes(
                archive.read(metadata[0]), headersonly=True
            )
        names = headers.get_all("Name", [])
        if (
            len(names) != 1
            or canonicalize_name(names[0]) != "aitm-core"
            or headers.get_all("Version") != [str(version)]
        ):
            raise Hold(
                "Core wheel embedded metadata differs from the authorized distribution and version"
            )
    except (BadZipFile, InvalidWheelFilename, RuntimeError) as error:
        raise Hold("cannot verify Core wheel distribution metadata") from error


def identify(directory, version, source, tree, expected_sha256):
    parsed = _valid_version(version)
    if not COMMIT.fullmatch(source) or not COMMIT.fullmatch(tree):
        raise Hold("require the full verified source commit and tree")
    artifact = _json(_file(directory, "artifact.json").read_bytes())
    if not isinstance(artifact, dict) or set(artifact) != {
        "source",
        "wheel",
        "sha256",
        "requirements_sha256",
    }:
        raise Hold("unexpected C59 artifact manifest fields")
    if (
        artifact["source"] != source
        or artifact["wheel"] != f"aitm_core-{parsed}-py3-none-any.whl"
    ):
        raise Hold("C59 artifact source or wheel filename differs")
    wheel = _file(directory, artifact["wheel"])
    recipe = _file(directory, "requirements.txt")
    wheel_info, recipe_info = _fingerprint(wheel), _fingerprint(recipe)
    if (
        wheel_info["sha256"] != artifact["sha256"]
        or recipe_info["sha256"] != artifact["requirements_sha256"]
    ):
        raise Hold("candidate wheel or requirements bytes differ from the C59 manifest")
    if expected_sha256 is not None and wheel_info["sha256"] != expected_sha256:
        raise Hold("candidate wheel differs from the independently approved SHA-256")
    _wheel_version(wheel, parsed)
    identity = {
        "repository": REPOSITORY,
        "version": version,
        "source": source,
        "wheel_sha256": wheel_info["sha256"],
    }
    return {
        "schema": "aitm.core-release/v1",
        **identity,
        "tree": tree,
        "tag": f"core-v{version}",
        "operation": sha256(_encoded(identity)).hexdigest(),
        "assets": {wheel.name: wheel_info, recipe.name: recipe_info},
    }


def write_manifest(directory, manifest):
    (directory / MANIFEST_NAME).write_bytes(_encoded(manifest))


def _id(value):
    if type(value) is not int or value <= 0:
        raise Hold("invalid numeric GitHub identifier")
    return value


def _markers(manifest, publishing_run=None):
    return (
        _encoded(
            {
                "operation": manifest["operation"],
                "manifest_sha256": sha256(_encoded(manifest)).hexdigest(),
                "publishing_run": publishing_run,
            }
        )
        .decode()
        .strip()
    )


def _observe(provider, manifest, expected, release_id=None, *, release_reader=None):
    tag, source = manifest["tag"], manifest["source"]
    commit = provider.tag(tag)
    if commit is not None and commit != source:
        raise Hold("GitHub tag points to another source")
    release = (
        provider.find(tag) if release_reader is None else release_reader(release_id)
    )
    if release is None:
        if release_id is not None:
            raise Hold("previously observed release is now missing")
        return None, {}, commit, None
    observed_id = _id(release.get("id"))
    if release_id is not None and release_id != observed_id:
        raise Hold("GitHub release ID changed")
    draft = release.get("draft")
    if (
        release.get("tag_name") != tag
        or type(draft) is not bool
        or release.get("prerelease") is not False
        or (draft and release.get("target_commitish") != source)
        or (not draft and commit != source)
    ):
        raise Hold("incompatible GitHub release identity or target")
    body = release.get("body")
    if draft:
        publishing_run = None
    else:
        if not isinstance(body, str):
            raise Hold("missing publishing run evidence")
        markers = _json(body)
        publishing_run = (
            markers.get("publishing_run") if isinstance(markers, dict) else None
        )
        if not isinstance(publishing_run, str) or not RUN_URL.fullmatch(publishing_run):
            raise Hold("missing publishing run evidence")
    if body != _markers(manifest, publishing_run):
        raise Hold(
            "existing GitHub release belongs to a different operation or candidate"
        )
    assets = {}
    ids = set()
    for asset in provider.assets(observed_id):
        name = asset.get("name")
        asset_id = _id(asset.get("id"))
        if (
            not isinstance(name, str)
            or name not in expected
            or name in assets
            or asset_id in ids
        ):
            raise Hold("unexpected or duplicate GitHub release asset")
        fingerprint = expected[name]
        api_url = (
            f"https://api.github.com/repos/{REPOSITORY}/releases/assets/{asset_id}"
        )
        url = f"{RELEASE_ROOT}/download/{quote(tag, safe='')}/{quote(name, safe='')}"
        if (
            asset.get("state") != "uploaded"
            or type(asset.get("size")) is not int
            or asset["size"] != fingerprint["size"]
            or asset.get("digest") != "sha256:" + fingerprint["sha256"]
            or asset.get("url") != api_url
            or (not draft and asset.get("browser_download_url") != url)
        ):
            raise Hold(f"GitHub release asset {name} lacks the expected verified bytes")
        assets[name] = {
            "id": asset_id,
            "name": name,
            "url": api_url if draft else url,
            **fingerprint,
        }
        ids.add(asset_id)
    if not draft and set(assets) != set(expected):
        raise Hold("published release is missing expected assets")
    return release, assets, commit, publishing_run


def reconcile(manifest, directory, provider, publishing_run):
    if not RUN_URL.fullmatch(publishing_run):
        raise Hold("require provenance for the exact publishing run")
    observed = identify(
        directory,
        manifest["version"],
        manifest["source"],
        manifest["tree"],
        manifest["wheel_sha256"],
    )
    if manifest != observed:
        raise Hold("transferred manifest differs from underlying candidate evidence")
    manifest_path = _file(directory, MANIFEST_NAME)
    if manifest_path.read_bytes() != _encoded(manifest):
        raise Hold("transferred manifest is not the verified canonical manifest")
    expected = {**manifest["assets"], MANIFEST_NAME: _fingerprint(manifest_path)}
    release, assets, commit, run = _observe(provider, manifest, expected)
    if release is None:
        release_id = _id(
            provider.create(manifest["tag"], manifest["source"], _markers(manifest))
        )
        release, assets, commit, run = _observe(
            provider, manifest, expected, release_id
        )
    else:
        release_id = release["id"]
    for name in sorted(expected.keys() - assets.keys()):
        if not release["draft"]:
            raise Hold("published release cannot accept another asset")
        asset_id = _id(provider.upload(release_id, _file(directory, name)))
        release, assets, commit, run = _observe(
            provider, manifest, expected, release_id
        )
        if assets.get(name, {}).get("id") != asset_id:
            raise Hold("uploaded asset ID was not observed")
    if set(assets) != set(expected):
        raise Hold("require all verified assets before publication")
    if release["draft"]:
        provider.finish(release_id, _markers(manifest, publishing_run))
        release, assets, commit, run = _observe(
            provider, manifest, expected, release_id
        )
        if run != publishing_run:
            raise Hold("publication was not observed for the expected publishing run")
    release_url = f"{RELEASE_ROOT}/tag/{quote(manifest['tag'], safe='')}"
    if release.get("html_url") != release_url:
        raise Hold("published release URL differs from the expected repository and tag")
    return {
        "schema": "aitm.core-observed-release/v1",
        "manifest": manifest,
        "release_id": release_id,
        "release_url": release_url,
        "tag_commit": commit,
        "publishing_run": run,
        "assets": [assets[name] for name in sorted(assets)],
    }


class GitHubReleaseReader:
    """Authenticated read-only adapter for exact release state."""

    def __init__(self, transport):
        self._transport = transport
        repository = self._read("")
        if (
            repository.get("id") != REPOSITORY_ID
            or repository.get("full_name") != REPOSITORY
        ):
            raise Hold("GitHub repository identity differs")

    def _read(self, endpoint):
        result = _json(self._transport.rest(endpoint))
        if not isinstance(result, dict):
            raise Hold("expected an object from GitHub")
        return result

    def _list(self, endpoint):
        return [
            item
            for page in self._transport.rest_pages(
                endpoint, repository_id=REPOSITORY_ID
            )
            for item in self._page(page)
        ]

    @staticmethod
    def _page(page):
        if not isinstance(page, list) or any(
            not isinstance(item, dict) for item in page
        ):
            raise Hold("expected a list of GitHub objects")
        return page

    def tag(self, tag):
        try:
            ref = self._read(f"git/ref/tags/{quote(tag, safe='')}")
        except GitHubTransportError as error:
            if error.kind == "not-found" and error.status == 404:
                return None
            raise
        if ref.get("ref") != f"refs/tags/{tag}":
            raise Hold("unexpected GitHub tag reference")
        target = ref.get("object")
        for _ in range(8):
            if not isinstance(target, dict):
                break
            digest = target.get("sha")
            if not isinstance(digest, str) or not COMMIT.fullmatch(digest):
                break
            if target.get("type") == "commit":
                return digest
            if target.get("type") != "tag":
                break
            annotated = self._read(f"git/tags/{digest}")
            if annotated.get("sha") != digest:
                break
            target = annotated.get("object")
        raise Hold("GitHub tag does not resolve to a verified commit")

    def find(self, tag):
        matches = [
            item
            for item in self._list("releases?per_page=100")
            if item.get("tag_name") == tag
        ]
        if len(matches) > 1:
            raise Hold("more than one GitHub release uses the exact tag")
        return next(iter(matches), None)

    def assets(self, release_id):
        return self._list(f"releases/{_id(release_id)}/assets?per_page=100")

    def release(self, release_id):
        return self._read(f"releases/{_id(release_id)}")


class GitHubRelease(GitHubReleaseReader):
    """Publish approved assets through the fixed repository."""

    def __init__(self, transport, token):
        if not re.fullmatch(r"[A-Za-z0-9_]+", token):
            raise Hold("invalid workflow release credential")
        super().__init__(transport)
        self._token = token

    def _write(self, method, endpoint, payload):
        response, _ = self._transport._request(
            method,
            self._transport._endpoint(endpoint),
            time.monotonic() + 90,
            1024 * 1024,
            _encoded(payload),
        )
        result = _json(response.body)
        if not isinstance(result, dict):
            raise Hold("release mutation result is unverified")
        return result

    def create(self, tag, source, body):
        return _id(
            self._write(
                "POST",
                "releases",
                {
                    "tag_name": tag,
                    "target_commitish": source,
                    "name": tag,
                    "body": body,
                    "draft": True,
                    "prerelease": False,
                    "generate_release_notes": False,
                },
            ).get("id")
        )

    def upload(self, release_id, path):
        query = urlencode({"name": path.name})
        url = f"https://uploads.github.com/repos/{REPOSITORY}/releases/{_id(release_id)}/assets?{query}"
        config = (
            f'header = "Authorization: Bearer {self._token}"\n'
            'header = "Content-Type: application/octet-stream"\n'
        ).encode()
        result = run_bounded(
            (
                "/usr/bin/curl",
                "--disable",
                "--fail",
                "--silent",
                "--show-error",
                "--proto",
                "=https",
                "--request",
                "POST",
                "--data-binary",
                f"@{path.resolve()}",
                "--config",
                "-",
                url,
            ),
            body=config,
            credentials={},
            timeout=90,
            limit=1024 * 1024,
        )
        if result.returncode:
            raise Hold("release asset upload is unverified")
        asset = _json(result.stdout)
        if not isinstance(asset, dict) or asset.get("name") != path.name:
            raise Hold("release asset upload returned an unexpected identity")
        return _id(asset.get("id"))

    def finish(self, release_id, body):
        result = self._write(
            "PATCH",
            f"releases/{_id(release_id)}",
            {
                "draft": False,
                "body": body,
                "make_latest": "false",
            },
        )
        if result.get("id") != release_id or result.get("draft") is not False:
            raise Hold("release publication response is unverified")


def _git(directory, *arguments):
    try:
        return subprocess.run(
            ("/usr/bin/git", *arguments),
            cwd=directory,
            capture_output=True,
            check=True,
            timeout=30,
        ).stdout
    except subprocess.SubprocessError as error:
        raise Hold("Git failed to verify the exact source or its ancestry") from error


def source_context(directory, source, controller, requested_version=None):
    """Verify the requested source and read its project metadata as data."""
    if not COMMIT.fullmatch(source) or not COMMIT.fullmatch(controller):
        raise Hold("require full source and controller commit IDs")
    if (
        _git(directory, "rev-parse", "--verify", "HEAD^{commit}").decode().strip()
        != controller
    ):
        raise Hold("workflow controller checkout differs")
    _git(directory, "merge-base", "--is-ancestor", source, controller)
    if (
        _git(directory, "rev-parse", "--verify", f"{source}^{{commit}}")
        .decode()
        .strip()
        != source
    ):
        raise Hold("expected a source commit ID")
    tree = (
        _git(directory, "rev-parse", "--verify", f"{source}^{{tree}}").decode().strip()
    )
    metadata = tomllib.loads(
        _git(directory, "show", f"{source}:packages/aitm-core/pyproject.toml").decode()
    )
    project = metadata.get("project", {})
    version = project.get("version")
    if project.get("name") != "aitm-core" or requested_version not in (None, version):
        raise Hold("Git source Core project metadata differs")
    _valid_version(version)
    return tree, version


def archive_source(directory, source, controller, destination, requested_version):
    context = source_context(directory, source, controller, requested_version)
    destination.mkdir()
    with TemporaryFile() as archive:
        try:
            subprocess.run(
                ("/usr/bin/git", "archive", "--format=tar", source),
                cwd=directory,
                stdout=archive,
                stderr=subprocess.PIPE,
                check=True,
                timeout=120,
            )
        except subprocess.SubprocessError as error:
            raise Hold("Git could not archive the verified source") from error
        archive.seek(0)
        try:
            with tarfile.open(fileobj=archive, mode="r:") as content:
                content.extractall(destination, filter="data")
        except tarfile.TarError as error:
            raise Hold("cannot extract the exact source archive") from error
    return context


def _workflow_provider(controller, expected_hash):
    if (
        os.environ.get("GITHUB_ACTIONS") != "true"
        or os.environ.get("GITHUB_REPOSITORY") != REPOSITORY
        or os.environ.get("GITHUB_REPOSITORY_ID") != str(REPOSITORY_ID)
        or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
        or os.environ.get("GITHUB_REF") != "refs/heads/trunk"
        or os.environ.get("GITHUB_SHA") != controller
        or os.environ.get("GITHUB_WORKFLOW_REF")
        != f"{REPOSITORY}/.github/workflows/core-release.yml@refs/heads/trunk"
        or not DIGEST.fullmatch(expected_hash or "")
    ):
        raise Hold(
            "publish requires the canonical trunk release workflow and an independently approved wheel hash"
        )
    token = os.environ.get("GH_TOKEN", "")
    gh = shutil.which("gh")
    if gh is None or not token:
        raise Hold("workflow GitHub credential or executable unavailable")
    transport = GhTransport(
        Path(gh).absolute(), REPOSITORY, token, repository_id=REPOSITORY_ID
    )
    return GitHubRelease(transport, token)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["archive", "identify", "publish"])
    parser.add_argument("--source", required=True)
    parser.add_argument("--controller", required=True)
    parser.add_argument("--version")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    try:
        if args.directory is None:
            raise Hold("require a candidate or source destination")
        if args.command == "archive":
            archive_source(
                Path.cwd(), args.source, args.controller, args.directory, args.version
            )
            return
        tree, version = source_context(
            Path.cwd(), args.source, args.controller, args.version
        )
        manifest = identify(
            args.directory, version, args.source, tree, args.expected_sha256
        )
        if args.command == "identify":
            write_manifest(args.directory, manifest)
            print(sha256(_encoded(manifest)).hexdigest())
            return
        if not args.version or args.receipt is None:
            raise Hold("publish requires an explicit version and receipt path")
        transferred = _file(args.directory, MANIFEST_NAME)
        if _fingerprint(transferred)[
            "sha256"
        ] != args.manifest_sha256 or transferred.read_bytes() != _encoded(manifest):
            raise Hold(
                "transferred manifest hash or bytes differ from verified evidence"
            )
        run_id, attempt = (
            os.environ.get("GITHUB_RUN_ID", ""),
            os.environ.get("GITHUB_RUN_ATTEMPT", ""),
        )
        run = (
            f"https://github.com/{REPOSITORY}/actions/runs/{run_id}/attempts/{attempt}"
        )
        if not RUN_URL.fullmatch(run):
            raise Hold("require exact hosted publishing run identity")
        provider = _workflow_provider(args.controller, args.expected_sha256)
        receipt = reconcile(manifest, args.directory, provider, run)
        args.receipt.write_bytes(_encoded(receipt))
    except (ValueError, OSError, GitHubTransportError) as error:
        parser.exit(1, f"Release held: {error}\n")


if __name__ == "__main__":
    main()
