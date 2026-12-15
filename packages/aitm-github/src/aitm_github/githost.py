"""Core host reads with explicit refusal of unqualified live effects."""

import re
from urllib.parse import quote

from aitm_core.models.common import RefObservation
from aitm_core.providers.githost import (
    FetchResult,
    ProtectionRules,
    ProtectResult,
    PublicationResult,
    RemoteRef,
)
from aitm_core.providers.managed import ManagedResult
from aitm_core.store.refs import RefIdentity

from .backlog import Backlog
from .evidence import Evidence
from .host import Unavailable, check
from .source import digest


class GitHub(Evidence, Backlog):
    def _url(self, repository):
        if repository != self.host.scope.repository:
            raise ValueError("Foreign repository")
        return "https://github.com/" + repository

    def _branch(self, target):
        self._url(target.repository)
        if not target.ref.name.startswith("refs/heads/"):
            raise ValueError("Expected branch ref")
        return quote(target.ref.name.removeprefix("refs/heads/"), safe="")

    def default_branch(self, repository):
        self._url(repository)
        name = self.host.repository()["default_branch"]
        return RemoteRef(repository=repository, ref=RefIdentity("refs/heads/" + name))

    def file_url(self, ref, path):
        if any(p in ("", ".", "..") for p in path.split("/")) or "\\" in path:
            raise ValueError("Expected relative path")
        return f"{self._url(ref.repository)}/blob/{self._branch(ref)}/{quote(path)}"

    def commit_url(self, repository, sha):
        if not re.fullmatch("[0-9a-f]{40}", sha):
            raise ValueError("Expected full commit")
        return self._url(repository) + "/commit/" + sha

    def fetch_candidate(self, ref):
        try:
            branch = self._branch(ref)
            self.host.repository()
            row = self.host.read("git/ref/heads/" + branch)
            check(row["ref"] == ref.ref.name and row["object"]["type"] == "commit")
            sha = row["object"]["sha"]
            self.commit_url(ref.repository, sha)
            observation = RefObservation(
                ref=row["ref"], observed_commit=sha, remote=ref.remote or ref.repository
            )
            return FetchResult(
                target=ref,
                status="observed",
                observation=observation,
                evidence=(digest(row),),
            )
        except Unavailable as error:
            pending = error.reason in ("unavailable", "missing", "throttled")
            return FetchResult(
                target=ref,
                status="pending" if pending else "unsupported",
                evidence=(error.reason, str(error.delay or "hold")),
            )
        except (ValueError, KeyError, TypeError, AttributeError):
            return FetchResult(target=ref, status="unsupported")

    def protect_branch(self, branch, rules: ProtectionRules):
        try:
            name = self._branch(branch)
            self.host.repository()
            rows = self.host.read("rules/branches/" + name)
            kinds = {r["type"] for r in rows}
            observed = dict(
                allow_deletion="deletion" not in kinds,
                allow_force_push="non_fast_forward" not in kinds,
                require_linear_history="required_linear_history" in kinds,
                require_pull_request="pull_request" in kinds,
            )
            gaps = [
                key for key, value in observed.items() if value != getattr(rules, key)
            ]
            # Effective rules alone do not prove bypass actors or classic protection.
            instructions = tuple(gaps) + (
                "Verify classic protection, ruleset layering and bypass actors manually.",
            )
            evidence = (
                digest(observed),
                digest(rules.model_dump()),
            )
        except Unavailable as error:
            instructions = (
                "Inspect repository plan and branch rule permissions before activation.",
            )
            evidence = (error.reason, str(error.delay or "manual"))
        except (KeyError, TypeError, ValueError):
            return ProtectResult(target=branch, rules=rules, status="unsupported")
        return ProtectResult(
            target=branch,
            rules=rules,
            status="manual",
            instructions=instructions,
            evidence=evidence,
            settings_url=self._url(branch.repository) + "/settings/rules",
        )

    def publish(self, intent):
        return PublicationResult(intent=intent, status="unsupported")

    def perform_managed(self, request, qualification):
        return ManagedResult(
            request=request,
            status="unsupported",
            reason="M3 authority unavailable (#1176)",
        )

    def qualify_ordered(self, request, intent):
        return None

    def dispatch_ordered(self, send, qualification):
        raise Unavailable("unqualified-broker")

    def observe_ordered(self, request, claim, dispatch):
        return None
