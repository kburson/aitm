"""Pure qualification fixtures. A proposal confers no dispatch authority."""

from dataclasses import asdict, dataclass

from aitm_core.providers.managed import (
    ChangeManagedReadiness,
    ManagedOperation,
    ManagedRequest,
    OrderedScope,
    PushManagedSource,
    RefreshManagedSource,
    RetargetManagedPullRequest,
)
from aitm_core.store.refs import RefIdentity

from .host import Scope, check
from .source import digest


@dataclass(frozen=True)
class Fixture:
    host: Scope
    attempt: str
    scope: OrderedScope
    held: bool = False
    protected: bool = False
    owned: bool = True
    default_branch: str = "main"
    fast_forward: tuple[str, str] | None = None
    pull_id: int | None = None
    creation_marker: str | None = None


@dataclass(frozen=True)
class Proposal:
    route: str
    key: str
    arguments: dict


@dataclass(frozen=True)
class Removal:
    key: str
    repository_id: int
    ref: str
    pull_request: str
    absent: bool


def retired(plan, *, absence_proof, closed):
    a = plan.arguments
    return (
        plan.route == "retire"
        and closed is True
        and isinstance(absence_proof, Removal)
        and absence_proof.absent is True
        and absence_proof
        == Removal(plan.key, a["repository_id"], a["ref"], a["pull_request"], True)
    )


def proposal(fixture: Fixture, op):
    s = fixture.scope
    expected = s.expected
    repo = fixture.host.repository
    ref = s.source.ref
    head = ref.removeprefix("refs/heads/")
    base = expected.target.ref.removeprefix("refs/heads/")
    RefIdentity(ref)
    RefIdentity(expected.target.ref)
    check(
        fixture.attempt
        and fixture.owned is True
        and fixture.held is False
        and (not s.hold or s.hold.decision == "clear")
    )
    check(
        s.provider == "github"
        and s.capability_version == 1
        and s.source.repository == expected.target.repository == repo
        and head != base
        and head != fixture.default_branch
        and not fixture.protected
    )
    check(
        expected.pull_request.isascii()
        and expected.pull_request.isdecimal()
        and int(expected.pull_request) > 0
    )
    key = digest(
        [
            asdict(fixture.host),
            fixture.attempt,
            s.model_dump(mode="json"),
            op.model_dump(mode="json"),
        ]
    )
    args = dict(
        repository_id=fixture.host.repository_id,
        ref=ref,
        expected=expected.source.commit,
        base=base,
        target_base=expected.target_base,
        pull_request=expected.pull_request,
    )
    if isinstance(op, ManagedRequest):
        for field in (
            "provider",
            "capability_version",
            "story",
            "operation_id",
            "role",
            "incarnation",
        ):
            check(getattr(s, field) == getattr(op, field))
        check(
            op.source.repository == op.target.repository == repo
            and op.source.remote is None
            and op.target.remote is None
            and op.source.ref.name == ref
            and op.target.ref.name == expected.target.ref
            and op.source_head == expected.source.commit
            and op.target_base == expected.target_base
        )
        if op.operation == ManagedOperation.PROVISION:
            check(op.pull_request is None and op.draft is not False)
            args.pop("pull_request")
            return Proposal(
                "draft",
                key,
                args | dict(head=head, draft=True, body=f"<!-- aitm.github/{key} -->"),
            )
        check(
            op.operation == ManagedOperation.RETIRE
            and op.pull_request == expected.pull_request
        )
        return Proposal("retire", key, args)
    check(op.scope == s)
    if isinstance(op, (PushManagedSource, RefreshManagedSource)):
        check(
            fixture.fast_forward == (expected.source.commit, op.result.commit)
            and op.result.commit != expected.source.commit
        )
        args.update(force=False, refspec=op.result.commit + ":" + ref)
    elif isinstance(op, ChangeManagedReadiness):
        check(expected.draft == (op.route == "ready"))
        args.update(draft=op.route == "redraft")
    elif isinstance(op, RetargetManagedPullRequest):
        RefIdentity(op.destination.ref)
        check(
            op.destination.repository == repo
            and op.destination.ref not in (ref, expected.target.ref)
        )
        args.update(
            destination=op.destination.ref.removeprefix("refs/heads/"),
            destination_base=op.destination_base,
        )
    else:
        check(False, "unsupported-route")
    return Proposal(op.route, key, args)


@dataclass(frozen=True)
class Recovery:
    status: str
    evidence: tuple[str, ...]
    retry_after: int | None = None


def recover(host, fixture, op):
    """Read-only broker simulation. Preserve the operation and observation pins."""
    from urllib.parse import quote

    from .evidence import Binding, _coordinates
    from .host import Unavailable

    plan = proposal(fixture, op)
    a = plan.arguments
    s = fixture.scope
    e = s.expected
    try:
        check(host.scope == fixture.host)
        repo = host.repository()
        check(repo["default_branch"] == fixture.default_branch)
        branch = s.source.ref.removeprefix("refs/heads/")
        target = a.get("destination", a["base"])
        base = a.get("destination_base", a["target_base"])
        head = op.result.commit if plan.route in ("push", "refresh") else a["expected"]
        marker = a.get("body", fixture.creation_marker)
        check(marker and fixture.pull_id)
        owner = repo["full_name"].split("/")[0]
        rows = host.read(
            f"pulls?state=all&head={quote(owner + ':' + branch, safe='')}&base={quote(target, safe='')}&per_page=100"
        )
        check(len(rows) == 1)
        number = int(e.pull_request)
        row = host.read(f"pulls/{number}")
        b = Binding(
            fixture.attempt,
            s.role,
            s.incarnation,
            number,
            fixture.pull_id,
            branch,
            head,
            getattr(op, "result", e.source).tree,
            target,
            base,
            plan.key,
            marker,
            host.scope.actor_id,
        )
        for r in (rows[0], row):
            _coordinates(r, b, repo["id"])
        check(
            row["body"] == marker
            and row["user"]["id"] == b.actor
            and row["merged"] is False
        )
        refs = host.read("git/matching-refs/heads/" + quote(branch, safe=""))
        check(type(refs) is list and len(refs) < 100)
        matches = [v for v in refs if v["ref"] == a["ref"]]
        if plan.route == "retire":
            proof = Removal(plan.key, repo["id"], a["ref"], e.pull_request, not matches)
            check(retired(plan, absence_proof=proof, closed=row["state"] == "closed"))
        else:
            check(row["state"] == "open" and row["draft"] is a.get("draft", e.draft))
            check(
                len(matches) == 1
                and matches[0]["object"]["type"] == "commit"
                and matches[0]["object"]["sha"] == head
            )
        return Recovery("verified", (plan.key, digest(asdict(b)), digest(refs)))
    except Unavailable as error:
        return Recovery("hold", (plan.key, error.reason), error.delay)
    except (ValueError, KeyError, TypeError, AttributeError, IndexError):
        return Recovery("hold", (plan.key, "invalid-readback"))
