"""Verify the selected private runtime and live Git inputs before a hosted read."""

import hashlib
import json
import sys
import tomllib
from dataclasses import dataclass
from importlib.util import find_spec
from pathlib import Path
from typing import Protocol
from zipfile import BadZipFile, ZipFile

from aitm_core.cli.read_repository import ReadRepository
from aitm_core.store.objects import GitCommandError, GitRuntimeProfile


class Conflict(ValueError):
    """A named input disagrees with the reviewed selection."""


class Unavailable(RuntimeError):
    """A required observation could not be established."""


@dataclass(frozen=True)
class Build:
    manifest: Path
    manifest_digest: str
    python_digest: str
    launcher_digest: str


@dataclass(frozen=True)
class Selection:
    root: Path
    build: Build
    project: str
    repository_id: int
    trunk: str
    planning: str
    candidate: str
    tree: str


@dataclass(frozen=True)
class Issue:
    number: int
    identity: int
    url: str
    title: str
    state: str
    body_digest: str
    acceptance_digest: str


@dataclass(frozen=True)
class HostedFacts:
    repository_id: int
    trunk: str
    planning: str
    actor: int
    target: Issue
    parent: Issue
    dependent: Issue
    item: int
    fields: tuple[tuple[str, str | float], ...]


class Reader(Protocol):
    def read(self) -> HostedFacts: ...


@dataclass(frozen=True)
class Observation:
    selection: Selection
    hosted: HostedFacts


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def installed_modules() -> dict[str, str | None]:
    return {
        name: spec.origin
        for name in ("aitm_core", "aitm_github")
        if (spec := find_spec(name))
    }


def _require(ok: bool, reason: str) -> None:
    if not ok:
        raise Conflict(reason)


def _verify_build(build: Build, repo: ReadRepository) -> None:
    raw = build.manifest.read_bytes()
    _require(
        hashlib.sha256(raw).hexdigest() == build.manifest_digest, "manifest changed"
    )
    manifest = json.loads(raw)
    python = Path(sys.executable)
    root = build.manifest.parent
    _require(
        manifest["executable"] == str(python)
        and digest(python) == build.python_digest
        and digest(root / "venv/bin/aitm") == build.launcher_digest,
        "wrong runtime",
    )
    _require(
        repo.is_commit(manifest["revision"])
        and repo.commit_tree_oid(manifest["revision"]) == manifest["tree"],
        "build source",
    )
    wheels = {p.name: digest(p) for p in (root / "wheels").glob("*.whl")}
    _require(wheels == manifest["wheels"], "wheel inventory")
    site = Path(manifest["site"])
    modules = installed_modules()
    # A matching version or an installation's own RECORD is insufficient.
    for name in ("aitm_core", "aitm_github"):
        origin = str(site / name / "__init__.py")
        _require(
            modules.get(name) == manifest["modules"][name] == origin, "wrong import"
        )
        matches = [w for w in wheels if w.startswith(name + "-")]
        _require(len(matches) == 1, "package wheel")
        with ZipFile(root / "wheels" / matches[0]) as archive:
            expected = {
                p
                for p in archive.namelist()
                if p.startswith(name + "/") and p.endswith(".py")
            }
            installed = {
                p.relative_to(site).as_posix() for p in (site / name).rglob("*.py")
            }
            _require(
                bool(expected)
                and installed == expected
                and all(
                    (site / path).read_bytes() == archive.read(path)
                    for path in expected
                ),
                "package contents",
            )


def _local(s: Selection, repo: ReadRepository) -> None:
    origin = repo._git("remote", "get-url", "--all", "origin").decode().rstrip("\n")
    _require(
        origin.removesuffix(".git")
        in ("git@github.com:kburson/aitm", "https://github.com/kburson/aitm"),
        "origin",
    )
    for name, oid in (("trunk", s.trunk), ("planning", s.planning)):
        _require(
            repo.require_direct_ref("refs/heads/" + name) == oid
            and repo.is_commit(oid),
            "local head",
        )
    _require(
        repo.read_head() == s.candidate
        and repo.is_commit(s.candidate)
        and repo.commit_tree_oid(s.candidate) == s.tree
        and repo.is_ancestor(s.trunk, s.candidate) is True,
        "candidate",
    )
    _require(
        not repo._git("status", "--porcelain=v1", "--untracked-files=all"),
        "dirty candidate",
    )
    for tree in {s.tree, repo.commit_tree_oid(s.trunk)}:
        raw = repo.read_blobs(tree, ["aitm.user.toml"])["aitm.user.toml"]
        if not raw:
            raise Unavailable("missing policy")
        policy = tomllib.loads(raw.decode())
        store = policy["store"]
        _require(
            bool(s.project)
            and store["uuid"] == s.project
            and store["repository"] == store["code_repository"] == "kburson/aitm"
            and (store["remote"], store["branch"], store["trunk"])
            == ("origin", "planning", "trunk")
            and isinstance(policy["extensions"]["enabled"], list)
            and "github" in policy["extensions"]["enabled"],
            "project policy",
        )


def observe(selection: Selection, reader: Reader) -> Observation:
    """No initialization, network Git fetch, state transition or evidence write."""
    try:
        profile = GitRuntimeProfile(
            environment={
                "GIT_OPTIONAL_LOCKS": "0",
                "GIT_NO_LAZY_FETCH": "1",
                "GIT_ALLOW_PROTOCOL": "",
            }
        )
        repo = ReadRepository(selection.root, "refs/heads/planning", profile=profile)
        _verify_build(selection.build, repo)
        _local(selection, repo)
        facts = reader.read()
        _require(
            (facts.repository_id, facts.trunk, facts.planning)
            == (selection.repository_id, selection.trunk, selection.planning),
            "hosted coordinates",
        )
        _local(selection, repo)
        _verify_build(selection.build, repo)
        return Observation(selection, facts)
    except Conflict:
        raise
    except (GitCommandError, OSError, ValueError, KeyError, TypeError, BadZipFile):
        raise Unavailable("local input unavailable") from None
