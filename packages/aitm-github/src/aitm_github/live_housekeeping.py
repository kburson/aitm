"""Pinned REST reads. No mutation credential is required by the reader."""

import json
import re
from dataclasses import dataclass, field
from http.client import HTTPSConnection
from urllib.parse import parse_qs, urlsplit

from aitm_core.housekeeping.operations import digest
from aitm_core.providers.housekeeping import Hold, Observation

BASE = "https://api.github.com"


@dataclass(frozen=True)
class Page:
    body: object
    next: str | None = None


def rest(token):
    if not token:
        raise Hold("missing read authorization")

    def get(url):
        parts = urlsplit(url)
        if (
            parts.scheme != "https"
            or parts.netloc != "api.github.com"
            or parts.fragment
        ):
            raise Hold("foreign REST endpoint")
        conn = HTTPSConnection("api.github.com", timeout=15)
        try:
            conn.request(
                "GET",
                parts.path + ("?" + parts.query if parts.query else ""),
                headers={
                    "User-Agent": "aitm-housekeeping",
                    "Authorization": "Bearer " + token,
                    "Accept": "application/vnd.github+json",
                },
            )
            response = conn.getresponse()
            if response.status in (401, 403):
                raise Hold("missing GitHub read permission")
            if response.status != 200:
                raise Hold("GitHub read denied or incomplete")
            links = {}
            for link in (response.getheader("Link") or "").split(","):
                if not link.strip():
                    continue
                match = re.fullmatch(
                    r'<([^<>]+)>;\s*rel="(next|prev|first|last)"', link.strip()
                )
                if not match or match[2] in links:
                    raise Hold("ambiguous pagination")
                links[match[2]] = match[1]
            if "last" in links and "next" not in links and links["last"] != url:
                raise Hold("missing next page")
            return Page(json.loads(response.read(8_000_001)), links.get("next"))
        except Hold:
            raise
        except Exception:
            raise Hold("GitHub read unavailable") from None
        finally:
            conn.close()

    return get


def project(owner, number):
    if (
        not re.fullmatch("[a-zA-Z0-9-]+", owner)
        or type(number) is not int
        or number < 1
    ):
        raise Hold("invalid project")
    return f"{BASE}/users/{owner}/projectsV2/{number}"


def list_project_fields(get, owner, number):
    root = project(owner, number) + "/fields"
    url = root
    result = []
    ids = set()
    for index in range(1, 101):
        try:
            page = get(url)
            if type(page.body) is not list or not page.body:
                raise Hold("missing fields")
            for row in page.body:
                key = row["id"]
                if type(key) is not int or key <= 0 or key in ids:
                    raise Hold("ambiguous field")
                ids.add(key)
                result.append(row)
            if page.next is None:
                return result
            url = page.next
            parts = urlsplit(url)
            params = parse_qs(parts.query, strict_parsing=True, keep_blank_values=True)
            if (
                parts.fragment
                or parts._replace(query="").geturl() != root
                or params.get("page") != [str(index + 1)]
                or any(len(vals) != 1 for vals in params.values())
            ):
                raise Hold("invalid next page")
        except Hold:
            raise
        except Exception:
            raise Hold("project fields incomplete") from None
    raise Hold("pagination limit")


@dataclass(frozen=True)
class Live:
    get: object
    scope: object
    actor: int
    owner: str
    number: int
    item: int
    issue: str
    bindings: object
    capabilities: dict = field(default_factory=dict)

    def one(self, path):
        page = self.get(path)
        if page.next is not None or type(page.body) is not dict:
            raise Hold("incomplete item")
        return page.body

    def observe(self, scope, target):
        try:
            url = project(self.owner, self.number)
            binding = self.bindings.lookup(target)
            if (
                scope != self.scope
                or scope.mode != "hosted"
                or target.authority != scope.repo
                or target.story != scope.story
                or binding.target != target
                or binding.project != scope.project
                or binding.item != scope.item
                or not self.issue
                or not scope.item
                or not scope.project
                or type(self.actor) is not int
                or self.actor <= 0
                or self.one(BASE + "/user")["id"] != self.actor
                or self.one(url)["node_id"] != scope.project
                or not binding.field_id.isdecimal()
                or type(self.item) is not int
                or self.item <= 0
            ):
                raise Hold("foreign target")
            row = self.one(f"{url}/items/{self.item}?fields={binding.field_id}")
            content = row["content"]
            if (
                row["project_url"] != url
                or row["node_id"] != scope.item
                or content["repository_url"] != BASE + "/repos/" + scope.repo
                or content["number"] != target.story
                or content["node_id"] != self.issue
                or not row["updated_at"]
            ):
                raise Hold("foreign item")
            (cell,) = row["fields"]
            if (
                str(cell["id"]) != binding.field_id
                or cell["data_type"] != binding.data_type
            ):
                raise Hold("foreign field")
            value = cell["value"]
            if value is not None and binding.data_type == "single_select":
                value = value["id"]
                if not isinstance(value, str) or not value:
                    raise Hold("invalid option")
            elif value is not None and binding.data_type == "text":
                value = value["raw"]
                if type(value) is not str:
                    raise Hold("invalid text")
            elif value is not None and binding.data_type == "linked_pull_requests":
                if type(value) is not list:
                    raise Hold("invalid PR list")
                ids = set()
                for pr in value:
                    number = pr["number"]
                    if (
                        type(number) is not int
                        or number <= 0
                        or number in ids
                        or pr["url"] != f"{BASE}/repos/{scope.repo}/pulls/{number}"
                    ):
                        raise Hold("foreign or duplicate PR")
                    ids.add(number)
                value = tuple(sorted(ids))
            elif value is not None and (
                binding.data_type != "number" or type(value) not in (int, float)
            ):
                raise Hold("unsupported field value")
            return Observation(value, digest([row["updated_at"], row["node_id"], cell]))
        except Hold:
            raise
        except Exception:
            raise Hold("authenticated observation unavailable") from None

    def apply(self, scope, delta, key):
        self.prepare_send(scope, delta)(key)

    def prepare_send(self, scope, delta):
        binding = self.bindings.lookup(delta.target)
        capability = self.capabilities.get((scope, binding))
        if not binding.writable or not callable(capability):
            raise Hold("repair manually with authorization and re-read before resuming")
        if self.observe(scope, delta.target) != delta.prior:
            raise Hold("stale target")

        def send(key):
            key.consume(scope, delta)
            capability(delta, key.key)

        return send
