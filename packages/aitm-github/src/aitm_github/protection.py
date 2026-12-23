"""Point-in-time planning branch inspection. No GitHub write capability."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from aitm_core.providers.githost import ProtectionRules, ProtectResult, RemoteRef

from .host import Unavailable, check
from .source import digest, positive

_REF = "refs/heads/planning"
_KINDS = ("deletion", "non_fast_forward", "required_linear_history")
_QUERY = """query PlanningProtection($owner:String!,$name:String!){
 viewer{databaseId}
 repository(owner:$owner,name:$name){
  databaseId nameWithOwner isPrivate isArchived viewerPermission
  branchProtectionRules(first:1){totalCount nodes{id} pageInfo{hasNextPage}}
  ref(qualifiedName:"refs/heads/planning"){name target{oid} branchProtectionRule{id}}
 }
}"""


@dataclass(frozen=True, slots=True)
class PlanningProtection:
    """Pass to ServicePorts(init_git_host=...) with independently verified pins.

    Pin expected_tip from the verified planning checkout, never from this read.
    The trusted exchange(method, path, body) returns complete decoded GitHub
    responses and must raise on errors, truncation or pagination. Call again
    for a new decision. A retained doctor receipt only describes the last call.
    """

    repository: str
    repository_id: int
    actor_id: int
    private: bool
    expected_tip: str
    ruleset_id: int
    exchange: Callable

    def __post_init__(self):
        if not (
            isinstance(self.repository, str)
            and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", self.repository)
            and self.repository.split("/")[1] not in (".", "..")
            and all(map(positive, (self.repository_id, self.actor_id, self.ruleset_id)))
            and type(self.private) is bool
            and isinstance(self.expected_tip, str)
            and re.fullmatch("[0-9a-f]{40}", self.expected_tip)
            and callable(self.exchange)
        ):
            raise ValueError("Invalid planning protection pins")

    def _read(self, method, path, body):
        try:
            return self.exchange(method, path, body)
        except Exception:
            # Caller-supplied transports may include credentials in their errors.
            raise Unavailable("planning-read-failed") from None

    def _check_ref(self):
        owner, name = self.repository.split("/")
        response = self._read(
            "POST",
            "graphql",
            dict(query=_QUERY, variables=dict(owner=owner, name=name)),
        )
        check(response.get("errors", []) == [])
        data = response["data"]
        repo = data["repository"]
        ref = repo["ref"]
        classic = repo["branchProtectionRules"]
        check(
            positive(data["viewer"]["databaseId"])
            and data["viewer"]["databaseId"] == self.actor_id
            and positive(repo["databaseId"])
            and repo["databaseId"] == self.repository_id
            and repo["nameWithOwner"] == self.repository
            and repo["isArchived"] is False
            and repo["isPrivate"] is self.private
            and repo["viewerPermission"] == "ADMIN"
            and ref["name"] == "planning"
            and ref["target"]["oid"] == self.expected_tip
            and ref["branchProtectionRule"] is None
            and type(classic["totalCount"]) is int
            and classic["totalCount"] == 0
            and classic["nodes"] == []
            and classic["pageInfo"]["hasNextPage"] is False
        )

    def _snapshot(self):
        self._check_ref()
        root = f"repos/{self.repository}"
        rows = self._read("GET", root + "/rules/branches/planning?per_page=100", None)
        check(type(rows) is list and len(rows) == len(_KINDS))
        for row in rows:
            check(
                positive(row["ruleset_id"])
                and row["ruleset_id"] == self.ruleset_id
                and row["ruleset_source"] == self.repository
                and row["ruleset_source_type"] == "Repository"
                and set(row)
                == {"ruleset_id", "ruleset_source", "ruleset_source_type", "type"}
            )
        check(sorted(r["type"] for r in rows) == list(_KINDS))
        detail = self._read("GET", f"{root}/rulesets/{self.ruleset_id}", None)
        check(
            positive(detail["id"])
            and detail["id"] == self.ruleset_id
            and detail["source"] == self.repository
            and detail["source_type"] == "Repository"
            and detail["target"] == "branch"
            and detail["enforcement"] == "active"
            and detail["current_user_can_bypass"] == "never"
            and detail["bypass_actors"] == []
            and detail["conditions"] == {"ref_name": {"include": [_REF], "exclude": []}}
            and sorted(detail["rules"], key=lambda row: row["type"])
            == [{"type": k} for k in _KINDS]
        )
        fingerprint = digest(detail)
        self._check_ref()
        return fingerprint

    def protect_branch(
        self, branch: RemoteRef, rules: ProtectionRules
    ) -> ProtectResult:
        """Recognize the exact planning policy or leave manual confirmation pending."""
        try:
            check(
                branch.repository == self.repository
                and branch.ref.name == _REF
                and branch.remote == "origin"
                and rules == ProtectionRules()
            )
            snapshot = self._snapshot()
            check(snapshot == self._snapshot())
        except (
            Unavailable,
            OSError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
        ):
            return ProtectResult(
                target=branch,
                rules=rules,
                status="manual",
                instructions=(
                    "Verify planning head, repository access, classic rules, effective rules and bypass actors before retrying.",
                ),
            )
        return ProtectResult(
            target=branch,
            rules=rules,
            status="already-protected",
            evidence=(
                f"planning:{self.expected_tip}",
                f"ruleset:{self.ruleset_id}",
                digest(
                    [
                        branch.model_dump(),
                        rules.model_dump(),
                        self.repository_id,
                        self.actor_id,
                        self.private,
                        self.expected_tip,
                        snapshot,
                    ]
                ),
            ),
        )
