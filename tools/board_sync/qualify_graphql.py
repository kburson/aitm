"""Qualify named board operations only against an approved disposable fixture."""

import argparse
import hashlib
import json
import os
import re
import sys
from contextlib import contextmanager
from dataclasses import dataclass, fields
from pathlib import Path

from tools.board_sync.graphql_reads import BoardGraphQLReads, GraphQLReadError, Query
from tools.board_sync.graphql_writes import (
    BoardGraphQLWrites,
    GraphQLMutationError,
    StalePlanningHead,
)
from tools.ci.github_transport import REPOSITORY, GitHubTransportError, _json

SCHEMA = "aitm.graphql-qualification/v1"
TOKEN_ENV = "AITM_GRAPHQL_QUALIFICATION_TOKEN"
MAX_APPROVAL = 8192
PROBE_FILE = ".aitm-qualification/graphql-probe.txt"
PROBE_TEXT = "AITM GraphQL qualification probe\n"
OID = re.compile(r"[0-9a-f]{40}")
ID = re.compile(r"[A-Za-z0-9_+/=.-]{1,128}")
BRANCH = re.compile(r"refs/heads/[A-Za-z0-9_-][A-Za-z0-9_/-]{0,99}")
SHARED_BRANCHES = {"trunk", "main", "master", "planning"}
REPOSITORY_FIELDS = (
    "id nameWithOwner isPrivate isArchived viewerPermission defaultBranchRef { name }"
)
ISSUE_FIELDS = """
id number state viewerCanUpdate viewerCanSetFields
issueFieldValues(first: 50) {
  pageInfo { hasNextPage }
  nodes { ... on IssueFieldTextValue { value field { ... on IssueFieldText { id } } } }
}
"""
ISSUE_PAGE = (
    """
query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) { """
    + REPOSITORY_FIELDS
    + """
    issues(first: 1, after: $after) {
      totalCount pageInfo { hasNextPage endCursor }
      nodes { id number state }
    }
  }
}
"""
)
TARGET_ISSUE = (
    """
query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) { """
    + REPOSITORY_FIELDS
    + """
    issue(number: $number) { """
    + ISSUE_FIELDS
    + """
      blockedBy(first: 1) {
        totalCount pageInfo { hasNextPage endCursor }
        nodes { number repository { nameWithOwner } }
      }
    }
  }
}
"""
)
BRANCH_BLOB = (
    """
query($owner: String!, $name: String!, $ref: String!, $expression: String!) {
  repository(owner: $owner, name: $name) { """
    + REPOSITORY_FIELDS
    + """
    ref(qualifiedName: $ref) { target { oid } }
    object(expression: $expression) {
      ... on Blob { text byteSize isBinary isTruncated }
    }
  }
}
"""
)


class QualificationError(RuntimeError):
    """A prerequisite or exact qualification observation was refused."""


class CleanupUnconfirmed(QualificationError):
    """A probe may have changed the fixture and requires operator inspection."""


def _match(pattern, value) -> bool:
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _text(value, limit: int) -> bool:
    try:
        return (
            isinstance(value, str)
            and 0 < len(value.encode()) <= limit
            and "\0" not in value
        )
    except UnicodeError:
        return False


@dataclass(frozen=True)
class IssuePin:
    number: int
    id: str

    @classmethod
    def parse(cls, value) -> "IssuePin":
        if (
            not isinstance(value, dict)
            or value.keys() != {"number", "id"}
            or type(value["number"]) is not int
            or not 0 < value["number"] <= 2**31 - 1
            or not _match(ID, value["id"])
        ):
            raise QualificationError(
                "approval requires exact existing issue numbers and node IDs"
            )
        return cls(value["number"], value["id"])


@dataclass(frozen=True)
class Approval:
    repository: str
    repository_id: str
    branch: str
    expected_head: str
    file_before: str
    target: IssuePin
    probe_blocker: IssuePin
    baseline_blocker: IssuePin
    field_id: str
    field_before: str

    @property
    def field_probe(self) -> str:
        return f"#{self.probe_blocker.number}"

    @classmethod
    def parse(cls, raw: bytes, digest: str) -> "Approval":
        if len(raw) > MAX_APPROVAL or hashlib.sha256(raw).hexdigest() != digest:
            raise QualificationError("approval manifest size or digest disagrees")
        try:
            data = _json(raw)
        except GitHubTransportError:
            raise QualificationError("invalid approval manifest JSON") from None
        if (
            not isinstance(data, dict)
            or data.keys()
            != {field.name for field in fields(cls)}
            | {"schema", "exclusive_fixture", "accept_branch_history"}
            or data["schema"] != SCHEMA
        ):
            raise QualificationError("unexpected approval manifest schema or fields")
        if (
            data.pop("exclusive_fixture") is not True
            or data.pop("accept_branch_history") is not True
        ):
            raise QualificationError(
                "approval must cover exclusive fixtures and persistent branch history"
            )
        data.pop("schema")
        for key in ("target", "probe_blocker", "baseline_blocker"):
            data[key] = IssuePin.parse(data[key])
        approval = cls(**data)
        repo, branch = approval.repository, approval.branch
        pins = (approval.target, approval.probe_blocker, approval.baseline_blocker)
        if (
            not _match(REPOSITORY, repo)
            or repo.lower() == "kburson/aitm"
            or repo.split("/")[1] in {".", ".."}
            or not _match(BRANCH, branch)
            or branch.removeprefix("refs/heads/").lower() in SHARED_BRANCHES
            or "//" in branch
            or branch.endswith("/")
            or not _match(OID, approval.expected_head)
            or not _match(ID, approval.repository_id)
            or not _match(ID, approval.field_id)
            or len({pin.number for pin in pins}) != 3
            or len({pin.id for pin in pins}) != 3
            or not _text(approval.file_before, 1024)
            or approval.file_before == PROBE_TEXT
            or not _text(approval.field_before, 256)
            or approval.field_before == approval.field_probe
        ):
            raise QualificationError(
                "approval requires distinct, pinned and isolated fixture coordinates"
            )
        return approval


class QualificationReads:
    """Own the bounded qualification selections and check their exact repository."""

    def __init__(self, approval: Approval, query: Query):
        self.approval = approval
        owner, name = approval.repository.split("/")
        self.variables = {"owner": owner, "name": name}
        self._query = query
        self.board = BoardGraphQLReads(approval.repository, self.query)

    def query(self, query: str, coordinates: dict[str, object]) -> dict[str, object]:
        try:
            return self._query(query, coordinates)
        except GitHubTransportError as error:
            raise QualificationError(f"fixture read failed ({error.kind})") from None

    def _repository(self, query, **coordinates):
        approval = self.approval
        row = self.query(query, {**self.variables, **coordinates}).get("repository")
        if (
            not isinstance(row, dict)
            or row.get("id") != approval.repository_id
            or row.get("nameWithOwner") != approval.repository
            or row.get("isPrivate") is not True
            or row.get("isArchived") is not False
            or row.get("viewerPermission") not in ("WRITE", "MAINTAIN", "ADMIN")
            or not isinstance(row.get("defaultBranchRef"), dict)
            or not _text(row["defaultBranchRef"].get("name"), 255)
            or f"refs/heads/{row['defaultBranchRef']['name']}" == approval.branch
        ):
            raise QualificationError(
                "missing fixture repository, isolation or write capability"
            )
        return row

    def issues(self) -> None:
        approval = self.approval
        expected = {
            pin.number: pin.id
            for pin in (
                approval.target,
                approval.probe_blocker,
                approval.baseline_blocker,
            )
        }
        seen = set()
        cursors = set()
        cursor = None
        for index in range(3):
            repo = self._repository(ISSUE_PAGE, after=cursor)
            try:
                page = repo["issues"]
                (row,) = page["nodes"]
                number = row["number"]
                if (
                    type(page["totalCount"]) is not int
                    or page["totalCount"] != 3
                    or type(number) is not int
                    or number in seen
                    or number not in expected
                    or expected[number] != row["id"]
                    or row["state"] != "OPEN"
                ):
                    raise ValueError
                seen.add(number)
                info = page["pageInfo"]
                if info["hasNextPage"] is not (index < 2):
                    raise ValueError
                if index < 2:
                    cursor = info["endCursor"]
                    if not _text(cursor, 1024) or cursor in cursors:
                        raise ValueError
                    cursors.add(cursor)
            except (KeyError, TypeError, ValueError):
                raise QualificationError(
                    "fixture issue mapping or cursor disagrees"
                ) from None

    def target(self) -> tuple[str | None, frozenset[int]]:
        approval = self.approval
        row = self._repository(TARGET_ISSUE, number=approval.target.number).get("issue")
        try:
            if (
                row["id"] != approval.target.id
                or type(row["number"]) is not int
                or row["number"] != approval.target.number
                or row["state"] != "OPEN"
                or row["viewerCanUpdate"] is not True
                or row["viewerCanSetFields"] is not True
                or row["issueFieldValues"]["pageInfo"]["hasNextPage"] is not False
                or not isinstance(row["issueFieldValues"]["nodes"], list)
            ):
                raise ValueError
            matching = [
                value["value"]
                for value in row["issueFieldValues"]["nodes"]
                if (value.get("field") or {}).get("id") == approval.field_id
            ]
            if len(matching) > 1 or any(not _text(value, 256) for value in matching):
                raise ValueError
            connection = row["blockedBy"]
            if (
                type(connection["totalCount"]) is not int
                or not 1 <= connection["totalCount"] <= 2
            ):
                raise ValueError
            if (
                connection["totalCount"] == 2
                and connection["pageInfo"]["hasNextPage"] is not True
            ):
                raise ValueError
            dependencies = self.board.dependency_rows(approval.target.id, connection)
            if any(
                entry["repository"]["nameWithOwner"] != approval.repository
                for entry in dependencies
            ):
                raise ValueError
            return next(iter(matching), None), frozenset(
                entry["number"] for entry in dependencies
            )
        except (TypeError, KeyError, ValueError, AttributeError):
            raise QualificationError(
                "fixture issue field, capability or nested relationship disagrees"
            ) from None

    def content(self, head: str) -> str:
        repo = self._repository(
            BRANCH_BLOB, ref=self.approval.branch, expression=f"{head}:{PROBE_FILE}"
        )
        try:
            blob = repo["object"]
            text = blob["text"]
            if (
                repo["ref"]["target"]["oid"] != head
                or blob["isBinary"] is not False
                or blob["isTruncated"] is not False
                or not _text(text, 1024)
                or type(blob["byteSize"]) is not int
                or blob["byteSize"] != len(text.encode())
            ):
                raise ValueError
        except (KeyError, TypeError, ValueError):
            raise QualificationError(
                "fixture branch or exact existing probe file disagrees"
            ) from None
        return text


@dataclass(frozen=True)
class Result:
    restored_head: str | None = None


@contextmanager
def _cleanup(label, restore):
    message = f"unconfirmed {label} cleanup; inspect the approved fixture"

    def finish():
        try:
            restore()
        except (RuntimeError, ValueError):
            raise CleanupUnconfirmed(message) from None

    try:
        yield
    except (QualificationError, GraphQLReadError) as error:
        # Contradictory or incomplete readback cannot authorize more writes.
        raise CleanupUnconfirmed(message) from error
    except (GitHubTransportError, GraphQLMutationError):
        # An unacknowledged request may have applied. Restore only a known state.
        finish()
        raise
    else:
        finish()


def _require(current, expected, label):
    if current != expected:
        raise QualificationError(f"fixture {label} readback disagrees")


class Qualification:
    def __init__(self, approval: Approval, client: BoardGraphQLWrites):
        self.approval = approval
        self.writes = client
        self.reads = QualificationReads(approval, client.graphql)

    def run(self, *, apply: bool) -> Result:
        approval = self.approval
        baseline = frozenset({approval.baseline_blocker.number})
        self.reads.issues()
        _require(
            self.reads.target(),
            (approval.field_before, baseline),
            "baseline field and blockers",
        )
        _require(
            self.reads.content(approval.expected_head),
            approval.file_before,
            "branch baseline",
        )
        if not apply:
            return Result()
        self._field(baseline)
        self._dependency(baseline)
        return Result(self._branch())

    def _field(self, baseline: frozenset[int]) -> None:
        approval = self.approval
        issue, field = approval.target.id, approval.field_id
        cleared = False

        def restore():
            value, blockers = self.reads.target()
            _require(blockers, baseline, "baseline blockers")
            if value == approval.field_before:
                return
            if value != approval.field_probe and not (cleared and value is None):
                raise QualificationError("field moved outside approved probe states")
            self.writes.set_field(issue, field, approval.field_before)
            _require(
                self.reads.target(), (approval.field_before, baseline), "field cleanup"
            )

        _require(
            self.reads.target(), (approval.field_before, baseline), "field precondition"
        )
        with _cleanup("field", restore):
            self.writes.set_field(issue, field, approval.field_probe)
            _require(self.reads.target(), (approval.field_probe, baseline), "set field")
            cleared = True
            self.writes.clear_field(issue, field)
            _require(self.reads.target(), (None, baseline), "clear field")

    def _dependency(self, baseline: frozenset[int]) -> None:
        approval = self.approval
        issue, blocker = approval.target.id, approval.probe_blocker.id
        added = baseline | {approval.probe_blocker.number}
        before = (approval.field_before, baseline)

        def restore():
            current = self.reads.target()
            if current == before:
                return
            _require(current, (approval.field_before, added), "added dependency")
            self.writes.remove_dependency(issue, blocker)
            _require(self.reads.target(), before, "dependency cleanup")

        self.reads.issues()
        _require(self.reads.target(), before, "dependency precondition")
        with _cleanup("dependency", restore):
            self.writes.add_dependency(issue, blocker)
            _require(
                self.reads.target(), (approval.field_before, added), "nested dependency"
            )

    def _branch(self) -> str:
        approval = self.approval
        old = approval.expected_head
        head = None
        restored = None

        def restore():
            nonlocal restored
            current = self.reads.board.branch_head(approval.branch)
            if head is None:
                _require(current, old, "branch after unconfirmed write")
                _require(
                    self.reads.content(old), approval.file_before, "branch baseline"
                )
                return
            _require(current, head, "known probe head")
            _require(self.reads.content(head), PROBE_TEXT, "branch probe bytes")
            restored = self.writes.commit_files(
                approval.branch,
                head,
                {PROBE_FILE: approval.file_before},
                "Restore the AITM GraphQL qualification fixture",
            ).oid
            if restored in {old, head}:
                raise QualificationError("restore did not return a new branch head")
            _require(
                self.reads.content(restored), approval.file_before, "branch cleanup"
            )

        _require(self.reads.content(old), approval.file_before, "branch precondition")
        with _cleanup("branch", restore):
            head = self.writes.commit_files(
                approval.branch,
                old,
                {PROBE_FILE: PROBE_TEXT},
                "Probe the AITM GraphQL qualification fixture",
            ).oid
            if head == old:
                raise QualificationError("probe did not return a new branch head")
            _require(self.reads.content(head), PROBE_TEXT, "branch mutation")
            try:
                self.writes.commit_files(
                    approval.branch,
                    old,
                    {PROBE_FILE: approval.file_before},
                    "Verify a stale AITM qualification pin is refused",
                )
            except StalePlanningHead:
                pass
            else:
                raise QualificationError("GitHub accepted a stale fixture head")
        if restored is None:
            raise CleanupUnconfirmed("unconfirmed branch cleanup")
        return restored


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gh", type=Path, required=True, help="absolute path to the selected gh binary"
    )
    parser.add_argument(
        "--approval-sha256",
        required=True,
        help="separately approved SHA-256 of JSON on stdin",
    )
    parser.add_argument(
        "--apply", action="store_true", help="run fixed mutations after preflight"
    )
    args = parser.parse_args(argv)
    try:
        approval = Approval.parse(
            sys.stdin.buffer.read(MAX_APPROVAL + 1), args.approval_sha256
        )
        token = os.environ.get(TOKEN_ENV)
        if not token:
            raise QualificationError(
                "the dedicated qualification credential is missing"
            )
        client = BoardGraphQLWrites(
            args.gh, approval.repository, token, max_bytes=512 * 1024, timeout=15
        )
        result = Qualification(approval, client).run(apply=args.apply)
    except (OSError, ValueError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "status": "qualified" if args.apply else "preflight",
                "repository": approval.repository,
                "approval_sha256": args.approval_sha256,
                "before_head": approval.expected_head,
                "restored_head": result.restored_head,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
