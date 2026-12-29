"""Configured Core issuers and the only supported edge, add one child."""

from dataclasses import dataclass, replace
from typing import Callable

from aitm_core.models.plan_entry import PlanEntrySource

from .backlog import Backlog
from .configured import Route, require
from .host import Unavailable
from .issuance import DraftIssuer, PlanEntryIssuer
from .source import digest, positive


@dataclass(frozen=True)
class IssueHost:
    route: Route
    claim: Callable | None = None
    pair: tuple | None = None

    @property
    def scope(self):
        return self

    @property
    def repository(self):
        return self.route.destination.repository

    @property
    def repository_id(self):
        return self.route.destination.repository_id

    @property
    def namespace(self):
        return self.route.destination.namespace

    @property
    def project(self):
        return self.route.destination.project

    @property
    def actor_id(self):
        return self.route.actor.actor

    @property
    def root(self):
        return f"repos/{self.repository}/issues"

    def check(self):
        self.route.check()

    def read(self, suffix):
        row = self.route.read(("GET", f"repos/{self.repository}/{suffix}"))
        if row is None and suffix.endswith("/parent"):
            raise Unavailable("missing")
        return row

    def inventory(self):
        rows = []
        seen = set()
        for page in range(1, 1001):
            batch = self.read(
                f"issues?state=all&sort=created&direction=asc&per_page=100&page={page}"
            )
            require(type(batch) is list and len(batch) <= 100)
            for row in batch:
                require(
                    positive(row["number"])
                    and row["number"] not in seen
                    and row["repository_url"]
                    == "https://api.github.com/repos/" + self.repository
                )
                seen.add(row["number"])
            rows.extend(batch)
            if len(batch) < 100:
                return rows
        raise Unavailable("incomplete-inventory")

    def issuer(self, intent):
        require(
            intent.delivery_target is not None
            and intent.delivery_target.ref == self.route.destination.code_ref
        )
        require(intent.operation_id == self.route.operation)
        factory = DraftIssuer if intent.parent is None else PlanEntryIssuer
        require(
            intent.source_kind == "draft" and intent.kind in ("epic", "story")
            if intent.parent is None
            else intent.kind == "story"
        )

        def active():
            self.route.active()
            if intent.parent is not None:
                source = intent.source
                require(isinstance(source, PlanEntrySource))
                require(
                    source.parent == intent.parent
                    and source.identity == intent.source_id
                    and source.digest == intent.source_digest
                    and source.kind == intent.source_kind
                )
                # The signed reader checks the published plan and selected action.
                require(
                    self.route.read(
                        (
                            "issue-plan-entry",
                            source.parent,
                            source.entry_key,
                            source.design_digest,
                            source.plan_digest,
                            source.entry_digest,
                        )
                    )
                    is True
                )
            return True

        return factory(replace(self, claim=lambda k, r: active()), intent, active)

    def confirm_creation(self, key, payload, ref):
        row = Backlog(self).issue(ref)
        require(row["body"] == payload["body"] and row["user"]["id"] == self.actor_id)
        self.route.receipt(key, "POST", self.root, payload, [ref.number, row["id"]])

    def link(self, action, child, parent):
        require(
            self.route.read(("link-plan-entry", parent.number, child.number)) is True
        )
        host = replace(self, pair=(child, parent))
        result = Backlog(host).edge(action, child, parent, "parent", True)
        if result.status == "completed":
            path, data, _ = host._link_request()
            self.route.receipt(
                "edge:" + digest(action.model_dump()),
                "POST",
                path,
                data,
                [child.number, parent.number],
            )
        return result

    def _link_request(self):
        child, parent = self.pair
        backlog = Backlog(self)
        c, p = backlog.issue(child), backlog.issue(parent)
        require(c["state"] == p["state"] == "open")
        return self.root + f"/{parent.number}/sub_issues", {"sub_issue_id": c["id"]}, p

    def _effect(self, key, method, path, data):
        require(method == "POST")

        def prior():
            if self.pair is None:
                require(path == self.root and key.startswith(("draft:", "plan-entry:")))
                require(self.claim(key, digest([method, path, data])))
                require(Backlog(self)._find(data["body"]) is None)
                return ["absent", data["body"]]
            child, parent = self.pair
            expected, body, p = self._link_request()
            require(key.startswith("edge:") and path == expected and data == body)
            require(
                self.route.read(("link-plan-entry", parent.number, child.number))
                is True
            )
            require(not Backlog(self)._relation(child.number, p, "parent"))
            return ["unlinked", p["id"], body]

        try:
            self.route._send(key, prior(), method, path, data, prior)
        except TimeoutError:
            raise Unavailable("unavailable") from None
