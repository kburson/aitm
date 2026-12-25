"""Issue identities and relationships. A write claim survives an uncertain reply."""

import re
from dataclasses import dataclass

from aitm_core.models.config import BacklogIssuer
from aitm_core.providers.backlog import (
    ActionKey,
    ActionResult,
    BacklogObservation,
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
    IssueRef,
)

from .host import Host, Unavailable, check
from .source import digest, positive


@dataclass(frozen=True)
class EdgeResult:
    status: str
    retry_after: int | None = None


INVALID = (KeyError, TypeError, IndexError, AttributeError, ValueError)


def _issue_url(issuer, repository, ref):
    if ref.issuer != issuer or not positive(ref.number):
        raise ValueError("Foreign issue")
    return f"https://github.com/{repository}/issues/{ref.number}"


def _require_binding(valid):
    if not valid:
        raise ValueError("Invalid public issue binding")


def _matches(observed, expected):
    return (
        type(observed) is dict
        and all(type(key) is str for key in observed)
        and observed.keys() == expected.keys()
        and all(
            type(observed[k]) is type(v) and observed[k] == v
            for k, v in expected.items()
        )
    )


def public_issue_urls(
    issuer: BacklogIssuer,
    approved: tuple[tuple[int, str], ...],
    repository: dict,
    issues: tuple[dict, ...],
) -> tuple[str, ...]:
    """Bind preapproved identities to a trusted coordinator's fresh GitHub projection."""
    _require_binding(type(issuer) is BacklogIssuer and issuer.backlog == "github")
    name = issuer.backlog_repository
    namespace = issuer.numbering_namespace
    _require_binding(
        type(name) is str
        and re.fullmatch(
            r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?/[A-Za-z0-9_.-]{1,100}", name
        )
        and name.split("/")[1] not in {".", ".."}
        and not name.lower().endswith(".git")
        and type(namespace) is str
        and re.fullmatch(r"[1-9][0-9]{0,15}", namespace)
        and positive(int(namespace))
    )
    _require_binding(
        _matches(
            repository,
            dict(
                databaseId=int(namespace),
                nameWithOwner=name,
                url=f"https://github.com/{name}",
                visibility="PUBLIC",
                isPrivate=False,
                isArchived=False,
            ),
        )
    )
    _require_binding(
        type(approved) is tuple
        and type(issues) is tuple
        and len(approved) == len(issues) > 0
    )
    numbers, nodes = set(), set()
    urls = []
    for pin, row in zip(approved, issues, strict=True):
        _require_binding(type(pin) is tuple and len(pin) == 2)
        number, node = pin
        _require_binding(
            positive(number)
            and type(node) is str
            and re.fullmatch(r"[A-Za-z0-9_-]+={0,2}", node)
            and number not in numbers
            and node not in nodes
        )
        numbers.add(number)
        nodes.add(node)
        url = _issue_url(issuer, name, IssueRef(issuer=issuer, number=number))
        _require_binding(
            _matches(row, dict(__typename="Issue", id=node, number=number, url=url))
        )
        urls.append(url)
    return tuple(urls)


class Backlog:
    name = "github"

    def __init__(self, host: Host, projector=None, *, audit_reader=None):
        self._audit_reader = audit_reader
        self.host = host
        self.projector = projector
        self.issuer = BacklogIssuer(
            backlog="github",
            backlog_repository=host.scope.repository,
            numbering_namespace=getattr(
                host.scope, "namespace", str(host.scope.repository_id)
            ),
        )

    def housekeeping_audit(self, story):
        if self._audit_reader is None:
            raise ValueError("controlled audit reader unavailable")
        scope, port = self._audit_reader(story)
        if (
            port.host is not self.host
            or scope.repo != self.host.scope.repository
            or scope.project != self.host.scope.project
        ):
            raise ValueError("foreign audit source")
        return scope, port

    def issue_url(self, ref):
        return _issue_url(self.issuer, self.host.scope.repository, ref)

    def _valid(self, row, n):
        return (
            positive(n)
            and row["number"] == n
            and positive(row["id"])
            and "pull_request" not in row
            and row["repository_url"]
            == "https://api.github.com/repos/" + self.host.scope.repository
        )

    def issue(self, ref):
        check(ref.issuer == self.issuer and positive(ref.number))
        row = self.host.read(f"issues/{ref.number}")
        check(self._valid(row, ref.number))
        return row

    def observe_issue(self, issue):
        if issue.issuer != self.issuer:
            return BacklogObservation(issue=issue, status="unsupported")
        try:
            self.host.repository()
            row = self.issue(issue)
            return BacklogObservation(
                issue=issue, status="present", evidence=(str(row["id"]),)
            )
        except Unavailable as error:
            pending = error.reason in ("missing", "unavailable", "throttled")
            return BacklogObservation(
                issue=issue,
                status="pending" if pending else "unsupported",
                evidence=(error.reason, str(error.delay or "hold")),
            )
        except INVALID:
            return BacklogObservation(issue=issue, status="unsupported")

    def prepare_identity(self, operation: GraduationIntent):
        if operation.issuer != self.issuer or not operation.shared:
            raise ValueError("Foreign or local issuer")
        key = digest(
            [
                "github.identity/v1",
                self.host.scope.repository_id,
                self.host.scope.actor_id,
                operation.model_dump(mode="json"),
            ]
        )
        return IdentityReservation(intent=operation, key=key)

    def _find(self, marker):
        if hasattr(self.host, "inventory"):
            rows = self.host.inventory()
        else:
            rows = self.host.read("issues?state=all&per_page=100")
            check(type(rows) is list and len(rows) < 100, "incomplete-inventory")
        found = [
            row
            for row in rows
            if "pull_request" not in row and row.get("body") == marker
        ]
        check(len(found) <= 1, "ambiguous")
        if not found:
            return None
        ref = IssueRef(issuer=self.issuer, number=found[0]["number"])
        row = self.issue(ref)
        check(
            row["id"] == found[0]["id"]
            and row["body"] == marker
            and row["user"]["id"] == self.host.scope.actor_id,
            "conflict",
        )
        return ref

    def create_or_reconcile(self, reservation):
        def result(status, **kw):
            return IdentityResult(reservation=reservation, status=status, **kw)

        try:
            if self.prepare_identity(reservation.intent) != reservation:
                return result("unsupported")
        except ValueError:
            return result("unsupported")
        marker = f"<!-- aitm.identity/v1 {reservation.key} -->"
        try:
            self.host.check()
            ref = self._find(marker)
            if ref is None:
                try:
                    self.host._effect(
                        "issue:" + reservation.intent.operation_id,
                        "POST",
                        "repos/" + self.host.scope.repository + "/issues",
                        dict(
                            title="AITM "
                            + reservation.intent.kind
                            + " "
                            + reservation.key[:12],
                            body=marker,
                        ),
                    )
                except Unavailable as error:
                    if error.reason not in ("unavailable", "already-claimed"):
                        raise
                ref = self._find(marker)
            if ref:
                return result("issued", issue=ref, evidence=(reservation.key,))
        except Unavailable as error:
            if error.reason in ("denied", "scope-mismatch", "unsupported"):
                return result("unsupported")
            return result(
                "uncertain",
                evidence=(error.reason, str(error.delay or "manual-reconcile")),
            )
        except INVALID:
            return result("uncertain", evidence=("invalid-response",))
        return result("uncertain", evidence=("manual-reconcile",))

    def _relation(self, subject, other, kind):
        if kind == "parent":
            try:
                row = self.host.read(f"issues/{subject}/parent")
            except Unavailable as error:
                if error.reason != "missing":
                    raise
                # A missing parent route alone is not proof that the API is supported.
                rows = self.host.read(
                    f"issues/{other['number']}/sub_issues?per_page=100"
                )
                check(
                    type(rows) is list
                    and len(rows) < 100
                    and not any(r["number"] == subject for r in rows),
                    "incomplete",
                )
                return False
            check(
                self._valid(row, other["number"]) and row["id"] == other["id"],
                "conflict",
            )
            return True
        rows = self.host.read(f"issues/{subject}/dependencies/blocked_by?per_page=100")
        check(type(rows) is list and len(rows) < 100, "incomplete")
        return any(
            r["id"] == other["id"] and self._valid(r, other["number"]) for r in rows
        )

    def edge(
        self,
        action: ActionKey,
        subject: IssueRef,
        other: IssueRef,
        kind: str,
        present: bool,
    ):
        if (
            kind not in ("parent", "blocked-by")
            or type(present) is not bool
            or subject == other
        ):
            return EdgeResult("unsupported")
        try:
            self.host.check()
            child = self.issue(subject)
            target = self.issue(other)
            if self._relation(subject.number, target, kind) == present:
                return EdgeResult("completed")
            if kind == "parent":
                suffix = f"issues/{other.number}/" + (
                    "sub_issues" if present else "sub_issue"
                )
                data = {"sub_issue_id": child["id"]}
            else:
                suffix = f"issues/{subject.number}/dependencies/blocked_by"
                data = {"issue_id": target["id"]} if present else None
                if not present:
                    suffix += f"/{target['id']}"
            try:
                self.host._effect(
                    "edge:" + digest(action.model_dump()),
                    "POST" if present else "DELETE",
                    f"repos/{self.host.scope.repository}/{suffix}",
                    data,
                )
            except Unavailable as error:
                if error.reason not in ("unavailable", "already-claimed"):
                    raise
            return EdgeResult(
                "completed"
                if self._relation(subject.number, target, kind) == present
                else "pending"
            )
        except Unavailable as error:
            if error.reason == "conflict":
                return EdgeResult("conflict")
            if error.reason in ("denied", "unsupported", "missing", "scope-mismatch"):
                return EdgeResult("unsupported")
            return EdgeResult("pending", error.delay)
        except INVALID:
            return EdgeResult("unsupported")

    def project_latest(self, publication, action):
        if self.projector is None or publication.issue.issuer != self.issuer:
            return ActionResult(
                publication=publication, action=action, status="unsupported"
            )
        return self.projector(self, publication, action)
