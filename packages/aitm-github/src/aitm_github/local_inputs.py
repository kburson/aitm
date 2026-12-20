"""Single-use REST observations for the explicitly selected local GitHub login."""

import hashlib
import json
import math
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from threading import Lock

from aitm_core.local_checks.inputs import (
    Conflict,
    HostedFacts,
    Issue,
    Observation,
    Selection,
    Unavailable,
    digest,
    observe,
)
from aitm_core.providers.housekeeping import Hold

from .project24 import FIELDS, PROJECT, URL, field

_REPO = "repos/kburson/aitm"
_BASE = "https://api.github.com/" + _REPO
_BOARD = "users/kburson/projectsV2/24"
_KEYS = ("status", "priority", "size", "rank", "estimate")


@dataclass(frozen=True)
class Key:
    number: int
    identity: int


@dataclass(frozen=True)
class Access:
    cli: Path
    cli_digest: str
    home: Path
    actor: int
    repository_id: int
    item: int
    parent: Key
    target: Key
    dependent: Key


def _same(actual, expected):
    if type(actual) is not type(expected) or actual != expected:
        raise Conflict("GitHub coordinate mismatch")


def routes(a: Access) -> dict[str, str]:
    keys = (a.parent, a.target, a.dependent)
    numbers = [k.number for k in keys]
    identities = [k.identity for k in keys]
    if (
        len(set(numbers)) != 3
        or len(set(identities)) != 3
        or any(
            type(i) is not int or i <= 0
            for i in [*numbers, *identities, a.actor, a.item, a.repository_id]
        )
    ):
        raise Conflict("invalid read coordinates")
    parent, target, dependent = [f"{_REPO}/issues/{n}" for n in numbers]
    ids = ",".join(str(FIELDS[key][1]) for key in _KEYS)
    return {
        "actor": "user",
        "repo": _REPO,
        "board": _BOARD,
        "fields": _BOARD + "/fields?per_page=100",
        "item": f"{_BOARD}/items?q=repo%3Akburson%2Faitm%20%23{a.target.number}&per_page=10&fields={ids}",
        "parent": parent,
        "target": target,
        "dependent": dependent,
        "children": parent + "/sub_issues?per_page=100",
        "incoming": target + "/dependencies/blocked_by?per_page=100",
        "blocking": target + "/dependencies/blocking?per_page=100",
        "blocked": dependent + "/dependencies/blocked_by?per_page=100",
        "trunk": _REPO + "/git/ref/heads/trunk",
        "planning": _REPO + "/git/ref/heads/planning",
    }


def _check_identity(row, key):
    _same(row["repository_url"], _BASE)
    _same(row["number"], key.number)
    _same(row["id"], key.identity)
    if "pull_request" in row:
        raise Conflict("unexpected pull request")


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise Unavailable("missing text")
    return value


def _issue(row, key):
    _check_identity(row, key)
    _same(row["html_url"], f"https://github.com/kburson/aitm/issues/{key.number}")
    _same(row["state"], "open")
    body = _text(row["body"])
    acceptance = body.partition("## Acceptance\n")[2]
    return Issue(
        key.number,
        key.identity,
        row["html_url"],
        _text(row["title"]),
        row["state"],
        hashlib.sha256(body.encode()).hexdigest(),
        hashlib.sha256(acceptance.encode()).hexdigest(),
    )


def _graph(rows, a):
    _same(rows["target"]["parent_issue_url"], f"{_BASE}/issues/{a.parent.number}")
    children = rows["children"]
    _same(rows["parent"]["sub_issues_summary"]["total"], len(children))
    _same(len({child["id"] for child in children}), len(children))
    matches = [child for child in children if child["id"] == a.target.identity]
    _same(len(matches), 1)
    _check_identity(matches[0], a.target)
    for name, source, side, expected in (
        ("blocking", "target", "total_blocking", a.dependent),
        ("blocked", "dependent", "total_blocked_by", a.target),
        ("incoming", "target", "total_blocked_by", None),
    ):
        edges = rows[name]
        _same(rows[source]["issue_dependencies_summary"][side], len(edges))
        _same(len(edges), int(expected is not None))
        if expected:
            _check_identity(edges[0], expected)


def _board(rows, a):
    board = rows["board"]
    _same(board["node_id"], PROJECT)
    _same(board["owner"]["login"], "kburson")
    _same(board["number"], 24)
    _same(board["state"], "open")
    _same(len(rows["item"]), 1)
    item = rows["item"][0]
    _same(item["id"], a.item)
    _same(item["project_url"], URL)
    _same(item["archived_at"], None)
    _same(item["content_type"], "Issue")
    _check_identity(item["content"], a.target)
    _same(len(item["fields"]), len(_KEYS))
    for key in _KEYS:
        field(rows["fields"], key)
        cell = field(item["fields"], key)
        value = cell["value"]
        if cell["data_type"] == "number":
            if type(value) not in (int, float) or not math.isfinite(value):
                raise Unavailable("invalid numeric field")
        else:
            value = _text(value["name"]["raw"])
        yield key, value


def _head(row, name):
    _same(row["ref"], "refs/heads/" + name)
    _same(row["object"]["type"], "commit")
    sha = row["object"]["sha"]
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise Unavailable("invalid ref")
    return sha


def _facts(rows, a):
    _same(rows["repo"]["id"], a.repository_id)
    _same(rows["repo"]["full_name"], "kburson/aitm")
    _same(rows["repo"]["default_branch"], "trunk")
    _graph(rows, a)
    return HostedFacts(
        a.repository_id,
        _head(rows["trunk"], "trunk"),
        _head(rows["planning"], "planning"),
        a.actor,
        _issue(rows["target"], a.target),
        _issue(rows["parent"], a.parent),
        _issue(rows["dependent"], a.dependent),
        a.item,
        tuple(_board(rows, a)),
    )


class LocalGitHubReader:
    """One capture per instance. The deadline never changes the user's login."""

    def __init__(
        self, selection: Access, transport=subprocess.run, clock=time.monotonic
    ):
        self.access = selection
        self._paths = routes(selection)
        self._transport = transport
        self._clock = clock
        self._end = clock() + 60
        self._claim = Lock()
        self._active = False

    def request(self, name, method="GET", body=None):
        if (
            method != "GET"
            or body is not None
            or name not in self._paths
            or not self._active
        ):
            raise Conflict("operation outside selected reads")
        a = self.access
        if not a.cli.is_absolute() or digest(a.cli) != a.cli_digest:
            raise Conflict("wrong GitHub CLI")
        remaining = self._end - self._clock()
        if remaining <= 0:
            raise Unavailable("expired reader")
        result = self._transport(
            [
                str(a.cli),
                "api",
                "--hostname",
                "github.com",
                "--method",
                "GET",
                "--include",
                "-H",
                "Cache-Control: no-cache",
                self._paths[name],
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            cwd="/",
            timeout=min(remaining, 15),
            env=dict(
                HOME=str(a.home),
                PATH="/usr/bin:/bin",
                GH_PROMPT_DISABLED="1",
                GH_NO_UPDATE_NOTIFIER="1",
                GH_NO_EXTENSION_UPDATE_NOTIFIER="1",
            ),
        )
        if self._clock() >= self._end or result.returncode:
            raise Unavailable("GitHub read failed or expired")
        head, sep, raw = result.stdout.replace(b"\r\n", b"\n").partition(b"\n\n")
        if (
            not sep
            or not re.match(rb"HTTP/[0-9.]+ 200(?: |\n|$)", head)
            or b"\nlink:" in head.lower()
        ):
            raise Unavailable("incomplete HTTP response")
        row = json.loads(raw)
        many = name in {"fields", "item", "children", "incoming", "blocking", "blocked"}
        if not isinstance(row, list if many else dict) or "errors" in row:
            raise Unavailable("incomplete payload")
        return row

    def read(self) -> HostedFacts:
        if not self._claim.acquire(blocking=False):
            raise Unavailable("reader already used")
        try:
            if not self.access.home.is_absolute() or not self.access.home.is_dir():
                raise Unavailable("missing login home")
            self._active = True
            _same(self.request("actor")["id"], self.access.actor)
            rows = {k: self.request(k) for k in self._paths if k != "actor"}
            _same(self.request("actor")["id"], self.access.actor)
            return _facts(rows, self.access)
        except Conflict:
            raise
        except (
            OSError,
            subprocess.SubprocessError,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            OverflowError,
            AttributeError,
            Hold,
        ):
            raise Unavailable("GitHub input unavailable") from None
        finally:
            self._active = False


def observe_installed(selection: Selection, access: Access) -> Observation:
    """Explicit composition without mounting a provider or a native installation."""
    _same(access.repository_id, selection.repository_id)
    return observe(selection, LocalGitHubReader(access))
