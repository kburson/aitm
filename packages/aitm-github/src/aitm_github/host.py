"""Scoped GitHub exchange for disposable provider qualification."""

import re
import time
from collections.abc import Callable
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from math import ceil

from .source import digest, positive

FIELDS = {
    "Status": "SINGLE_SELECT",
    "Actual": "NUMBER",
    "Cost": "NUMBER",
    "Actual coverage": "TEXT",
    "Cost coverage": "TEXT",
    "Owner revision": "TEXT",
}
CONFIG = """query Configuration($owner:String!, $number:Int!){
 user(login:$owner){projectV2(number:$number){id title public closed viewerCanUpdate
 fields(first:100){pageInfo{hasNextPage} nodes{
 ... on ProjectV2FieldCommon{id name dataType}
 ... on ProjectV2SingleSelectField {options{id name}}
 }}}}}"""


@dataclass(frozen=True)
class Scope:
    """Trusted coordinator pins, separate from submitted requests."""

    repository: str
    repository_id: int
    project: str
    project_number: int
    actor_id: int
    fields: tuple[tuple[str, str], ...]
    project_title: str = "AITM M2 524 disposable qualification"

    def __post_init__(self):
        if (
            not re.fullmatch(r"[A-Za-z0-9-]+/aitm-m2-524-[a-z0-9-]+", self.repository)
            or not all(
                map(positive, (self.repository_id, self.project_number, self.actor_id))
            )
            or not self.project
            or len(self.fields) != len(FIELDS)
            or set(dict(self.fields)) != set(FIELDS)
            or len({v for k, v in self.fields if v}) != len(FIELDS)
        ):
            raise ValueError("Require exact disposable repository and field pins")


class Failure(Exception):
    """Transport supplies status and normalized retry headers only."""

    def __init__(self, status, headers):
        super().__init__("GitHub request failed")
        self.status = status
        self.headers = headers


class Unavailable(RuntimeError):
    def __init__(self, reason, delay=None):
        super().__init__(reason)
        self.reason = reason
        self.delay = delay


def check(condition, reason="scope-mismatch"):
    if not condition:
        raise Unavailable(reason)


def _failure(error):
    h = error.headers
    if (
        error.status == 429
        or "retry-after" in h
        or (error.status == 403 and h.get("x-ratelimit-remaining") == "0")
    ):
        try:
            seconds = (
                int(h["retry-after"])
                if "retry-after" in h
                else ceil(int(h["x-ratelimit-reset"]) - time.time())
            )
        except (KeyError, ValueError, TypeError):
            return Unavailable("throttled", 60 if error.status == 429 else None)
        return Unavailable("throttled", max(1, seconds))
    return Unavailable(
        {401: "denied", 403: "denied", 404: "missing", 422: "unsupported"}.get(
            error.status, "unavailable"
        )
    )


@dataclass(frozen=True)
class Host:
    scope: Scope
    exchange: Callable
    claim: Callable

    def _call(self, method, path, data=None):
        try:
            return self.exchange(method, path, data)
        except Failure as error:
            raise _failure(error) from None
        except (OSError, TimeoutError, ValueError):
            raise Unavailable("unavailable") from None

    def _repository_visibility(self, row):
        check(row["private"] is True, "repository-public")

    def _project_visibility(self, project):
        return project["public"] is False

    def repository(self):
        row = self._call("GET", "repos/" + self.scope.repository)
        check(row["id"] == self.scope.repository_id, "repository-id")
        check(row["full_name"] == self.scope.repository, "repository-name")
        self._repository_visibility(row)
        check(row["archived"] is False, "repository-archived")
        return row

    def read(self, suffix):
        return self._call("GET", f"repos/{self.scope.repository}/{suffix}")

    def query(self, query, **variables):
        result = self._call("POST", "graphql", dict(query=query, variables=variables))
        check(not result.get("errors") and result.get("data"), "graphql-unavailable")
        return result["data"]

    def check(self):
        row = self.repository()
        check(
            self._call("GET", "user")["id"] == self.scope.actor_id
            and row["permissions"]["push"] is True,
            "denied",
        )
        project = self.query(
            CONFIG,
            owner=self.scope.repository.split("/")[0],
            number=self.scope.project_number,
        )["user"]["projectV2"]
        check(
            project
            and project["title"] == self.scope.project_title
            and project["id"] == self.scope.project
            and self._project_visibility(project)
            and project["closed"] is False
            and project["viewerCanUpdate"] is True,
            "project-unavailable",
        )
        check(project["fields"]["pageInfo"]["hasNextPage"] is False, "partial-fields")
        fields = {
            f["name"]: f for f in project["fields"]["nodes"] if f["name"] in FIELDS
        }
        for key, identifier in self.scope.fields:
            check(
                sum(f["name"] == key for f in project["fields"]["nodes"]) == 1
                and fields[key]["id"] == identifier
                and fields[key]["dataType"] == FIELDS[key],
                "field-mismatch-" + key,
            )
        return fields

    def _effect(self, key, method, path, data, *, conditional=None):
        """Claim before dispatch. A consumed key authorizes readback only."""
        self.check()
        request = digest(
            [self.scope.repository_id, self.scope.project, method, path, data]
        )
        if conditional is not None:
            # A conditional transport receives no generic HTTP dispatch authority.
            check(method == "COMPARE" and path == "housekeeping")
            return conditional(key, request)
        check(self.claim(key, request) is True, "already-claimed")
        return self._call(method, path, data)


_active = ContextVar("github_provider")


@contextmanager
def configured(provider):
    token = _active.set(provider)
    try:
        yield provider
    finally:
        _active.reset(token)


def current():
    try:
        return _active.get()
    except LookupError:
        raise Unavailable("host-unbound") from None


# Separate schema for controlled metrics boards. GitHub's unconditional
# GraphQL mutations do not implement the required transactional port.
METRICS_FIELDS = {
    "Estimate": "NUMBER",
    "Estimate basis": "TEXT",
    "Metrics state": "TEXT",
    "Report revision": "TEXT",
    **{
        metric + suffix: kind
        for metric in ("Actual", "Agent Effort", "Cost")
        for suffix, kind in (("", "NUMBER"), (" coverage", "TEXT"), (" basis", "TEXT"))
    },
}
