"""Point-in-time planning branch inspection. No GitHub write capability."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from aitm_core.providers.githost import ProtectionRules, ProtectResult, RemoteRef

from .host import Failure, Unavailable, check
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


def _valid_repository(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", value) is not None
        and value.split("/")[1] not in (".", "..")
    )


class _Ineligible(Exception):
    """Confirmed change invalidates any prior acknowledgement."""


def planning_reads(get):
    """Adapt an authorized GET returning status, headers and complete decoded JSON."""

    def exchange(method, path, body):
        if method != "GET" or body is not None:
            raise ValueError("Expected a read-only planning request")
        status, headers, data = get(path)
        if status != 200:
            message = data.get("message") if isinstance(data, dict) else None
            raise ProtectionFailure(status, headers, message)
        return data

    return exchange


class ProtectionFailure(Failure):
    """Trusted GET transport reports only a normalized plan restriction."""

    def __init__(self, status, headers, message):
        headers = {
            name.lower(): str(value)
            for name, value in headers.items()
            if name.lower() in ("retry-after", "x-ratelimit-remaining")
        }
        super().__init__(status, headers)
        self.upgrade = (
            status == 403
            and "retry-after" not in headers
            and headers.get("x-ratelimit-remaining") != "0"
            and message
            == "Upgrade to GitHub Pro or make this repository public to enable this feature."
        )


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
    ruleset_id: int | None
    exchange: Callable

    def __post_init__(self):
        if not (
            _valid_repository(self.repository)
            and positive(self.repository_id)
            and positive(self.actor_id)
            and (
                positive(self.ruleset_id) or (self.private and self.ruleset_id is None)
            )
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

    def _check_identity(self, actor_id, repository_id, canonical_name, private):
        # A missing or malformed observation is not evidence of a change.
        check(
            positive(actor_id)
            and positive(repository_id)
            and _valid_repository(canonical_name)
            and type(private) is bool
        )
        if (actor_id, repository_id, canonical_name, private) != (
            self.actor_id,
            self.repository_id,
            self.repository,
            self.private,
        ):
            raise _Ineligible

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
        self._check_identity(
            data["viewer"]["databaseId"],
            repo["databaseId"],
            repo["nameWithOwner"],
            repo["isPrivate"],
        )
        if repo["viewerPermission"] in ("READ", "WRITE", "MAINTAIN", "TRIAGE"):
            raise _Ineligible
        ref = repo["ref"]
        classic = repo["branchProtectionRules"]
        check(
            repo["isArchived"] is False
            and repo["viewerPermission"] == "ADMIN"
            and ref["name"] == "planning"
            and ref["target"]["oid"] == self.expected_tip
        )
        bound = ref["branchProtectionRule"]
        if isinstance(bound, dict) and isinstance(bound.get("id"), str) and bound["id"]:
            raise _Ineligible
        if (
            positive(classic["totalCount"])
            and isinstance(classic["nodes"], list)
            and len(classic["nodes"]) == 1
            and isinstance(classic["nodes"][0]["id"], str)
            and classic["nodes"][0]["id"]
            and classic["pageInfo"]["hasNextPage"] is (classic["totalCount"] > 1)
        ):
            raise _Ineligible
        check(
            bound is None
            and type(classic["totalCount"]) is int
            and classic["totalCount"] == 0
            and classic["nodes"] == []
            and classic["pageInfo"]["hasNextPage"] is False
        )

    def _snapshot(self):
        self._check_ref()
        root = f"repos/{self.repository}"
        rows = self._read("GET", root + "/rules/branches/planning?per_page=100", None)
        # Validate the entire observation before comparing it with our policy.
        # Other rulesets and parameterized rules still prove availability.
        check(type(rows) is list)
        for row in rows:
            check(
                positive(row["ruleset_id"])
                and isinstance(row["ruleset_source"], str)
                and row["ruleset_source"].strip()
                and row["ruleset_source_type"]
                in ("Repository", "Organization", "Enterprise")
                and isinstance(row["type"], str)
                and row["type"].strip()
                and isinstance(row.get("parameters", {}), dict)
            )
        expected = [
            dict(
                type=kind,
                ruleset_id=self.ruleset_id,
                ruleset_source=self.repository,
                ruleset_source_type="Repository",
            )
            for kind in _KINDS
        ]
        if sorted(rows, key=lambda row: row["type"]) != expected:
            raise _Ineligible
        detail = self._read("GET", f"{root}/rulesets/{self.ruleset_id}", None)
        # Establish availability independently of enforcement. Once GitHub
        # confirms the pinned branch ruleset, any policy mismatch requires
        # configuration, never a return to prior plan-based consent.
        check(
            positive(detail["id"])
            and detail["id"] == self.ruleset_id
            and detail["source"] == self.repository
            and detail["source_type"] == "Repository"
            and detail["target"] == "branch"
            and detail["enforcement"] in ("active", "disabled", "evaluate")
        )
        if not (
            detail["enforcement"] == "active"
            and detail["current_user_can_bypass"] == "never"
            and detail["bypass_actors"] == []
            and detail["conditions"] == {"ref_name": {"include": [_REF], "exclude": []}}
            and sorted(detail["rules"], key=lambda row: row["type"])
            == [{"type": k} for k in _KINDS]
        ):
            raise _Ineligible
        fingerprint = digest(detail)
        self._check_ref()
        return fingerprint

    def _restricted(self, path):
        try:
            result = self.exchange("GET", path, None)
        except ProtectionFailure as error:
            check(error.upgrade)
            return True
        except Exception:
            raise Unavailable("planning-read-failed") from None
        check(
            (isinstance(result, list) and all(positive(rule["id"]) for rule in result))
            if path.endswith("/rulesets")
            else isinstance(result, dict)
            and isinstance(result["url"], str)
            and result["url"].strip()
        )
        return False

    def _plan_check(self):
        root = f"repos/{self.repository}"
        user = self._read("GET", "user", None)
        repo = self._read("GET", root, None)
        self._check_identity(user["id"], repo["id"], repo["full_name"], repo["private"])
        check(
            repo["archived"] is False
            and type(repo["permissions"]["admin"]) is bool
            and repo["owner"]["type"] in ("User", "Organization")
            and isinstance(repo["owner"]["login"], str)
            and repo["owner"]["login"].strip()
        )
        if (
            repo["owner"]["type"] != "User"
            or repo["owner"]["login"] != self.repository.split("/")[0]
            or repo["permissions"]["admin"] is not True
        ):
            return False
        ref = self._read("GET", root + "/git/ref/heads/planning", None)
        check(
            ref["ref"] == _REF
            and ref["object"]["type"] == "commit"
            and ref["object"]["sha"] == self.expected_tip
        )
        return self._restricted(root + "/rulesets") and self._restricted(
            root + "/branches/planning/protection"
        )

    def protect_branch(
        self, branch: RemoteRef, rules: ProtectionRules
    ) -> ProtectResult:
        return self.inspect_protection(branch, rules)

    def inspect_protection(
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
            if self.ruleset_id is None:
                check("limitation" in ProtectResult.model_fields)
                if not self._plan_check() or not self._plan_check():
                    raise _Ineligible
                return ProtectResult(
                    target=branch,
                    rules=rules,
                    status="unsupported",
                    limitation=dict(
                        provider="github",
                        host="github.com",
                        actor=str(self.actor_id),
                        repository_id=str(self.repository_id),
                        visibility="private",
                        reason="plan",
                        missing=_KINDS,
                        tip=self.expected_tip,
                        authorized=True,
                        remaining_verified=True,
                    ),
                    instructions=(
                        "GitHub Free doesn’t support these protections for your private planning branch. You can upgrade to GitHub Pro to keep the repository private, or make the repository public on GitHub Free. Only choose public visibility if anyone may see the code, planning records and commit history. Either way, configure the branch rules and rerun setup.",
                    ),
                )
            snapshot = self._snapshot()
            check(snapshot == self._snapshot())
        except _Ineligible:
            extra = (
                {"invalidate_acceptance": True}
                if "limitation" in ProtectResult.model_fields
                else {}
            )
            return ProtectResult(
                target=branch,
                rules=rules,
                status="manual",
                instructions=(
                    "Recheck administrator access and configure available branch rules.",
                ),
                **extra,
            )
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
