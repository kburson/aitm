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
