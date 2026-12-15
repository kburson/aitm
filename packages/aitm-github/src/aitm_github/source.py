"""Legacy source v1. Every request has an explicit inventory and fixed authority."""

import json
import re
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from hashlib import sha256
from http.client import HTTPSConnection
from math import ceil
from secrets import token_hex
from typing import Literal
from urllib.parse import parse_qs, urlsplit

import rfc8785

NAME = "kburson/ai-task-manager"
REPO_ID = 1229884288
ROOT = "/repos/" + NAME
MEDIA = "application/vnd.github.raw+json"
BASE_FIELDS = (
    "kind",
    "repository_id",
    "issue_id",
    "number",
    "url",
    "created_at",
    "updated_at",
    "after_cutoff",
    "present",
    "body_sha256",
)
ISSUE_FIELDS = ("title", "labels", "state", "state_reason", "closed_at")
MAX_BYTES = 8 << 20


def digest(data):
    return sha256(rfc8785.dumps(data)).hexdigest()


def require(condition):
    if not condition:
        raise ValueError("Invalid source scope or response")


def positive(value):
    return type(value) is int and 0 < value < 2**53


def timestamp(value):
    require(
        type(value) is str
        and re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value
        )
    )
    datetime.fromisoformat(value)
    return value


@dataclass(frozen=True)
class Predicate:
    id: str
    version: int = 1
    start: str | None = None
    end: str | None = None
    actors: tuple[int, ...] = ()
    prefix: tuple[str, ...] = ()
    contains: tuple[str, ...] = ()

    def __post_init__(self):
        require(
            type(self.version) is int
            and self.version == 1
            and re.fullmatch(r"[a-z][a-z0-9-]{0,63}", self.id)
        )
        for group in (self.actors, self.prefix, self.contains):
            require(type(group) is tuple and len(group) <= 16)
        require(all(map(positive, self.actors)))
        require(
            (self.prefix or self.contains)
            and all(
                type(s) is str and 0 < len(s.encode()) <= 256
                for s in self.prefix + self.contains
            )
        )

    def matches(self, row):
        body = row["body"]
        return (
            body is not None
            and (self.start is None or self.start <= row["created_at"])
            and (self.end is None or row["created_at"] <= self.end)
            and (not self.actors or actor(row) in self.actors)
            and (not self.prefix or body.startswith(self.prefix))
            and (not self.contains or any(s in body for s in self.contains))
        )


@dataclass(frozen=True)
class Selection:
    repository: str
    repository_id: int
    issues: tuple[int, ...]
    cutoff: str
    predicate: Predicate
    page_size: int = 50
    comment_limit: int = 100
    include_actor: bool = False

    def __post_init__(self):
        require(
            self.repository == NAME
            and positive(self.repository_id)
            and self.repository_id == REPO_ID
        )
        require(
            type(self.issues) is tuple
            and 1 <= len(self.issues) <= 10
            and all(map(positive, self.issues))
            and len(set(self.issues)) == len(self.issues)
        )
        require(type(self.predicate) is Predicate and type(self.include_actor) is bool)
        require(
            positive(self.page_size)
            and positive(self.comment_limit)
            and self.page_size <= self.comment_limit <= 100
        )
        cutoff = timestamp(self.cutoff)
        start = "" if self.predicate.start is None else timestamp(self.predicate.start)
        end = cutoff if self.predicate.end is None else timestamp(self.predicate.end)
        require(
            start <= end <= cutoff
            and datetime.fromisoformat(cutoff) <= datetime.now(UTC)
        )

    def manifest(self):
        actor_fields = ("actor_id",) if self.include_actor else ()
        return asdict(self) | dict(
            schema="aitm.github.source/v1",
            media=MEDIA,
            issue_fields=BASE_FIELDS + ISSUE_FIELDS + actor_fields,
            comment_fields=BASE_FIELDS + ("comment_id",) + actor_fields,
            predicate_sha256=digest(asdict(self.predicate)),
        )


@dataclass(frozen=True)
class Response:
    status: int
    data: bytes
    headers: dict[str, str]


def _public_get(path):
    connection = HTTPSConnection("api.github.com", timeout=15)
    try:
        connection.request(
            "GET",
            path,
            headers={
                "Accept": MEDIA,
                "User-Agent": "aitm-github-source",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        response = connection.getresponse()
        data = response.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES)
        return Response(
            response.status, data, {k.lower(): v for k, v in response.getheaders()}
        )
    finally:
        connection.close()


@dataclass(frozen=True)
class Record:
    metadata: dict
    body: bytes | None
    digest: str


@dataclass(frozen=True)
class Result:
    status: Literal["complete", "more", "unavailable", "incomplete"]
    records: tuple[Record, ...] = ()
    pages: tuple[dict, ...] = ()
    cursor: str | None = None
    retry_after: int | None = None
    reason: str | None = None


def actor(row):
    value = row["user"]["id"]
    require(positive(value))
    return value


def _record(row, issue, number, include_actor, comment=False):
    url = f"https://github.com/{NAME}/issues/{number}"
    require(
        positive(row["id"])
        and timestamp(row["created_at"]) <= timestamp(row["updated_at"])
    )
    require(row["body"] is None or type(row["body"]) is str)
    if comment:
        require(row["issue_url"] == f"https://api.github.com{ROOT}/issues/{number}")
        url += f"#issuecomment-{row['id']}"
        fields = dict(comment_id=row["id"])
    else:
        require(
            positive(row["number"])
            and row["number"] == number
            and row["state"] in ("open", "closed")
        )
        require(
            type(row["title"]) is str
            and (row["state_reason"] is None or type(row["state_reason"]) is str)
        )
        require(
            row["closed_at"] is None or timestamp(row["closed_at"]) >= row["created_at"]
        )
        fields = {key: row[key] for key in ISSUE_FIELDS}
        fields["labels"] = [label["name"] for label in row["labels"]]
        require(all(type(s) is str for s in fields["labels"]))
    require(row["html_url"] == url)
    body = row["body"].encode() if row["body"] is not None else None
    metadata = (
        dict(
            kind="comment" if comment else "issue",
            repository_id=REPO_ID,
            issue_id=issue,
            number=number,
            url=url,
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            after_cutoff=False,
            present=body is not None,
            body_sha256=None if body is None else sha256(body).hexdigest(),
        )
        | fields
    )
    if include_actor:
        metadata["actor_id"] = actor(row)
    return metadata, body


def _next(link, number, page, size, expected):
    if not link:
        return False
    found = False
    seen = set()
    for part in link.split(","):
        match = re.fullmatch(r'\s*<([^>]+)>;\s*rel="(prev|first|last|next)"\s*', part)
        require(match and match[2] not in seen)
        seen.add(match[2])
        url = urlsplit(match[1])
        require(
            url.scheme == "https"
            and url.netloc == "api.github.com"
            and not url.fragment
        )
        require(
            url.path
            in [
                f"{root}/issues/{number}/comments"
                for root in (ROOT, f"/repositories/{REPO_ID}")
            ]
        )
        query = parse_qs(url.query, strict_parsing=True)
        require(
            set(query) == {"page", "per_page"}
            and query["per_page"] == [str(size)]
            and len(query["page"]) == 1
        )
        target = int(query["page"][0])
        if match[2] == "next":
            require(target == page + 1)
            found = True
        elif match[2] == "last":
            require(target == (expected + size - 1) // size and target >= page)
        elif match[2] == "prev":
            require(page > 1 and target == page - 1)
        else:
            require(page > 1 and target == 1)
    return found


class _Stopped(Exception):
    def __init__(self, reason="transport", delay=None):
        self.reason = reason
        self.delay = delay


class Reader:
    def __init__(self, selection: Selection, *, _get=_public_get):
        require(type(selection) is Selection)
        self._selection = selection
        self._get = _get
        self._request = digest(selection.manifest())
        self._cursor = None
        self._index = self._page = self._seen = 0
        self._ids = set()
        self._done = False
        self._admitted = False

    def _fetch(self, path):
        from http.client import HTTPException

        for attempt in range(2):
            try:
                response = self._get(path)
            except (OSError, HTTPException):
                if attempt:
                    raise _Stopped() from None
                continue
            if response.status == 200:
                value = json.loads(response.data.decode())
                return (
                    value,
                    response.headers.get("link", ""),
                    sha256(response.data).hexdigest(),
                )
            headers = response.headers
            if "retry-after" in headers:
                value = headers["retry-after"]
                delay = (
                    int(value)
                    if value.isdecimal()
                    else ceil(parsedate_to_datetime(value).timestamp() - time.time())
                )
                raise _Stopped("rate-limit", max(1, delay))
            if response.status in (403, 429):
                if (
                    headers.get("x-ratelimit-remaining") == "0"
                    and "x-ratelimit-reset" in headers
                ):
                    raise _Stopped(
                        "rate-limit",
                        max(1, ceil(int(headers["x-ratelimit-reset"]) - time.time())),
                    )
                if (
                    response.status == 429
                    or b"secondary rate limit" in response.data.lower()
                ):
                    raise _Stopped("rate-limit", 60)
            if response.status in (401, 403):
                raise _Stopped("permission")
            if response.status == 404:
                raise _Stopped("missing")
            if 300 <= response.status < 400:
                raise _Stopped("redirect")
            if response.status not in (502, 503, 504):
                break
        raise _Stopped()

    def read(self, cursor=None):
        if (
            self._done
            or cursor != self._cursor
            or digest(self._selection.manifest()) != self._request
        ):
            return Result("incomplete", reason="cursor")
        self._done = True
        try:
            if not self._admitted:
                repo, _, self.identity_sha256 = self._fetch(ROOT)
                require(
                    repo["id"] == REPO_ID
                    and positive(repo["id"])
                    and repo["full_name"] == NAME
                )
                self._admitted = True
            return self._step()
        except (
            _Stopped,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            OverflowError,
            RecursionError,
        ) as error:
            return Result(
                "incomplete" if self._admitted else "unavailable",
                retry_after=getattr(error, "delay", None),
                reason=getattr(
                    error, "reason", "invalid-page" if self._admitted else "identity"
                ),
            )

    def _step(self):
        request = self._selection
        number = request.issues[self._index]
        path = f"{ROOT}/issues/{number}"
        page = self._page
        records = []
        evaluated = excluded = outside = 0

        def select(row, comment=False):
            nonlocal evaluated, outside
            metadata, body = _record(
                row, self._issue, number, request.include_actor, comment
            )
            if row["created_at"] > request.cutoff:
                outside += 1
                return
            if comment:
                evaluated += 1
                if not request.predicate.matches(row):
                    return
            metadata["after_cutoff"] = row["updated_at"] > request.cutoff
            records.append(Record(metadata, body, digest(metadata)))

        if page == 0:
            row, _, raw = self._fetch(path)
            require(
                positive(row["id"])
                and positive(row["number"])
                and row["number"] == number
            )
            self._issue = row["id"]
            if "pull_request" in row:
                require(row["html_url"] == f"https://github.com/{NAME}/pull/{number}")
                excluded = 1
            else:
                select(row)
            if not records:
                self._index += 1
            else:
                self._expected = row["comments"]
                require(
                    type(self._expected) is int
                    and 0 <= self._expected <= request.comment_limit
                )
                self._page = 1
                self._seen = 0
        else:
            size = request.page_size
            path += f"/comments?per_page={size}&page={page}"
            rows, link, raw = self._fetch(path)
            require(
                type(rows) is list
                and len(rows) == min(size, self._expected - self._seen)
            )
            more = _next(link, number, page, size, self._expected)
            self._seen += len(rows)
            require(more == (self._seen < self._expected))
            for row in rows:
                require(row["id"] not in self._ids)
                self._ids.add(row["id"])
                select(row, True)
            if more:
                self._page += 1
            else:
                self._page = 0
                self._index += 1
        receipt = dict(
            path=path,
            number=number,
            issue_id=self._issue,
            page=page,
            response_sha256=raw,
            predicate_id=request.predicate.id,
            version=1,
            predicate_sha256=request.manifest()["predicate_sha256"],
            evaluated=evaluated,
            selected=len(records) if page else 0,
            excluded_pr=excluded,
            rows=1 if page == 0 else len(rows),
            post_cutoff=outside,
            expected_comments=self._expected if page or records else None,
            record_digests=[r.digest for r in records],
        )
        if self._index == len(request.issues):
            return Result("complete", tuple(records), (receipt,))
        self._done = False
        self._cursor = digest([self._request, self._index, self._page, token_hex(16)])
        return Result("more", tuple(records), (receipt,), self._cursor)

    def collect(self):
        cursor = None
        records = []
        pages = []
        while True:
            result = self.read(cursor)
            records.extend(result.records)
            pages.extend(result.pages)
            if result.status != "more":
                return Result(
                    result.status,
                    tuple(records),
                    tuple(pages),
                    retry_after=result.retry_after,
                    reason=result.reason,
                )
            cursor = result.cursor

    @property
    def selection(self):
        return self._selection

    def receipt(self, source_revision: str, wheel_sha256: str, source_tree: str):
        """Acquire proof from a fresh reader without returning acquired text."""
        from importlib.metadata import version

        require(
            re.fullmatch("[0-9a-f]{40}", source_revision)
            and re.fullmatch("[0-9a-f]{64}", wheel_sha256)
            and re.fullmatch("[0-9a-f]{40}", source_tree)
        )
        result = self.collect()
        require(
            result.status == "complete" and any(p["selected"] for p in result.pages)
        )
        return dict(
            schema="aitm.github.receipt/v1",
            capability="legacy-source/v1",
            version=version("aitm-github"),
            source_revision=source_revision,
            source_tree=source_tree,
            replay="selected-bytes-required",
            wheel_sha256=wheel_sha256,
            selection=self.selection.manifest(),
            request_sha256=self._request,
            repository_sha256=self.identity_sha256,
            acquired_at=datetime.now(UTC).isoformat(),
            cutoff_rule="created-at-inclusive-current-bytes",
            status=result.status,
            covered=["issues", "selected-comments"],
            unsupported=["pull-requests", "other-comments", "history", "approvals"],
            pages=list(result.pages),
            records=[
                dict(
                    kind=r.metadata["kind"],
                    issue_id=r.metadata["issue_id"],
                    id=r.metadata.get("comment_id", r.metadata["issue_id"]),
                    url=r.metadata["url"],
                    body_sha256=r.metadata["body_sha256"],
                    record_sha256=r.digest,
                    after_cutoff=r.metadata["after_cutoff"],
                )
                for r in result.records
            ],
        )


def verify_receipt(
    proof: dict,
    trusted_sha256: str,
    selection: Selection,
    source_revision: str,
    wheel_sha256: str,
    source_tree: str,
    *,
    expected_version: str = "0.2.0",
):
    """Verify the independently retained proof pin and consumer selection."""
    try:
        return (
            digest(proof) == trusted_sha256
            and proof["schema"] == "aitm.github.receipt/v1"
            and proof["status"] == "complete"
            and proof["capability"] == "legacy-source/v1"
            and proof["version"] == expected_version
            and expected_version in ("0.1.0", "0.2.0")
            and proof["source_tree"] == source_tree
            and proof["covered"] == ["issues", "selected-comments"]
            and proof["unsupported"]
            == ["pull-requests", "other-comments", "history", "approvals"]
            and proof["replay"] == "selected-bytes-required"
            and proof["cutoff_rule"] == "created-at-inclusive-current-bytes"
            and _consistent(proof, selection)
            and proof["source_revision"] == source_revision
            and proof["wheel_sha256"] == wheel_sha256
            and digest(proof["selection"])
            == proof["request_sha256"]
            == digest(selection.manifest())
            and {p["number"] for p in proof["pages"] if p["page"] == 0}
            == set(selection.issues)
            and sum(p["selected"] for p in proof["pages"]) > 0
        )
    except (ValueError, TypeError, KeyError, IndexError, StopIteration, OverflowError):
        return False


def _consistent(proof, selection):
    pages = iter(proof["pages"])
    records = iter(proof["records"])
    seen = set()
    for number in selection.issues:
        page = next(pages)
        expected = page["expected_comments"]
        issue = page["issue_id"]
        require(positive(issue))
        skipped = page["excluded_pr"] + page["post_cutoff"]
        if skipped:
            require(skipped == 1 and expected is None)
            count = 0
        else:
            require(type(expected) is int and 0 <= expected <= selection.comment_limit)
            count = max(1, ceil(expected / selection.page_size))
        for index in range(count + 1):
            path = f"{ROOT}/issues/{number}"
            if index:
                page = next(pages)
                path += f"/comments?per_page={selection.page_size}&page={index}"
                require(
                    page["rows"]
                    == min(
                        selection.page_size,
                        expected - (index - 1) * selection.page_size,
                    )
                )
                require(
                    page["excluded_pr"] == 0
                    and page["post_cutoff"] + page["evaluated"] == page["rows"]
                )
            else:
                require(page["rows"] == 1 and page["evaluated"] == 0)
            require(
                page["path"] == path
                and page["page"] == index
                and page["number"] == number
                and page["issue_id"] == issue
                and page["expected_comments"] == expected
            )
            require(
                page["predicate_id"] == selection.predicate.id
                and page["version"] == 1
                and page["predicate_sha256"] == selection.manifest()["predicate_sha256"]
            )
            require(0 <= page["selected"] <= page["evaluated"] <= page["rows"])
            require(
                len(page["record_digests"])
                == (page["selected"] if index else 1 - skipped)
            )
            for entry in page["record_digests"]:
                row = next(records)
                kind = "comment" if index else "issue"
                url = f"https://github.com/{NAME}/issues/{number}"
                if index:
                    url += f"#issuecomment-{row['id']}"
                else:
                    require(row["id"] == issue)
                key = kind, row["id"]
                require(
                    positive(row["id"])
                    and key not in seen
                    and row["kind"] == kind
                    and row["issue_id"] == issue
                    and row["url"] == url
                    and row["record_sha256"] == entry
                )
                seen.add(key)
    return next(pages, None) is None and next(records, None) is None
