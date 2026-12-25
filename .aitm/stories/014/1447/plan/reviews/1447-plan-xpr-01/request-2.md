Formal direct XPR for kburson/aitm #1447, plan only, round 2. Independent reviewer Grok 4.7 High. Codex author and responder. Evaluate the complete target SHA-256 e1c6c4864823fa117a82e1a393e66d834115cdb03de75b214cc91acf13dc0b2e supplied below. No tools or delegation. Identify material correctness, scope or evidence issues. Decide independently. Return Markdown under 500 words with explicit ACCEPT or REVISE naming kind and digest, open finding IDs with actionable reasons or explicitly none. Accept only if all material findings resolved. Do not require actual implementation at document stage.
TARGET START
# #1447 · Implementation plan for design d259c9b8b33b8ab67248ce82ae19dca21a9f29684dff484e57933ef4b922de7f

1. Pin trunk 2e44bea8fac4004538df67af75165fa7d4291ba1. Preserve the installed Host refusal baseline. Require separate formal Grok 4.7 High design and plan acceptances on exact bytes, durable planning readback, clear ordinary admission and unchanged ownership and base before any implementation. Work in codex/1447-draft. Stop on scope expansion or four agent-hours including reviews.
2. Start with failing isolated provider tests in packages/aitm-github/tests/test_pilot_draft.py using injected Exchange, clock, policy, publication and ledger fakes. Exercise successful create, dropped reply and observation, duplicate dispatch, repeated hidden reads, duplicate/foreign/malformed evidence, missing or conflicting ledger entry, consumed-before-send interruption, publication mismatch, policy and expiry changes before and after claim, foreign intent, child, target, actor, Project, repository and visibility drift. Include an unrelated row before consumption and appearing after consumption, each with zero sends, and an unrelated row alongside the match on observation with no acceptance. Assert send counts and unchanged private behavior.
3. In packages/aitm-github/src/aitm_github add pilot_draft.py with immutable grant, operator dependencies and opt-in issuer. Keep Host visibility hooks private in host.py. Share the existing draft marker and payload derivation in issuance.py to prevent drift. Keep Core and private dispatch semantics unchanged. Use a private per-call host with restricted effect and strict inventory/detail validation using the existing issuer. Use only draft plus the stable draft semantic key for atomic exclusivity across operations, tokens and grants. Bind the durable stored digest to the canonical grant, actual full reservation, claim token and exact ordinary request digest. Require complete empty issue inventory, authorized publication predicate, scope, policy and time before consumption and again after successful consumption and matching durable readback immediately before the one POST. Require matching durable binding, current scope and authority, complete singleton list and consistent detail before acceptance. Reject unrelated rows, ambiguity, partial reads or missing proof. Fail closed on invalid inputs or unavailable dependencies. No new persistent service.
4. Run provider suite, formatting, lint, external call guard and applicable CI equivalents. Build clean wheels offline and install to an isolated environment. Verify imports from installed packages, no network or credentials, Git file-only, and record wheel hashes. Use disposable local repositories and real Core intake to publish one synthetic draft. Pin policy, grant, prior and inputs. First run installed graduate against a foreign target, visibility drift, expired grant and preexisting unrelated row in separate isolated fixtures with zero creates and no issued identity. Drive installed main with graduate, simulating a single issue persistence then TimeoutError. Check exact published reservation and claim against local Git, durable SQLite consume before transport and pending result without identity. Restart with graduate resume in separate processes. Check hidden and duplicate views fail closed before exact readback. Require verified publication and issue 1, exactly one claim and create across processes. Save failing private baseline, exact builds, pinned inputs, replay method, redacted claim and receipt, effects, measured effort and all installed negative results under this story. No hosted pilot.
5. Open one PR against trunk. Record head, tree, independent SAR and authenticated CI, trusted verification, separate direct Grok 4.7 High PR XPR and explicit acceptance of current head. Preserve all review rounds on planning. Revalidate after drift. Merge only with green required gates. Check landed tree, sign retrospective with cost coverage, link PR, reconcile issue and Project and retain evidence. Leave #1402 open.
TARGET END
Design reference
# #1447 · One public disposable parent

The installed GitHub Host checks a private repository and private user Project. Keep that policy for every existing caller. Provide an explicit provider port PilotDraftIssuer passed by a trusted operator to installed Core main(draft_issuer=...). No configuration toggle, discovery change, transport, child path or live authority. The disconnected test uses synthetic inputs only.

## Authority

A frozen pilot grant pins one validated disposable Scope (owner/name and numeric ID, user Project number, node, title and exact required field IDs, actor ID), one approved synthetic shared epic DraftSource intent including source digests, issuer and exact repository with refs/heads/trunk, a policy SHA-256, expiry in UTC epoch seconds. Inventory is a phase-specific precondition outside the grant. Parent and finalization must be absent. Only Core's generated operation ID can vary from the prepared intent. The trusted operator independently selects the disposable pair and synthetic content, excludes production, supplies complete authoritative reads, exclusive access, non-retrying exchange and a single durable ledger across invocations. Never derive grant or current facts from submitted commands. No new coordinator.

Use the existing Core reservation and generation-one dispatch claim with no predecessor or origin. At admission check time and current policy. Before effects and acceptance also require an independent injected predicate proving this exact reservation and claim are published and still authorized for this grant. Both paths recheck the disposable scope and visibility, approved intent except operation ID, issuer, trunk ref, policy, expiry and published generation-one claim. Missing, expired or changed authority cannot authorize either path. Empty inventory and no previous consumption permit the one atomic consumption. Empty inventory with that fresh successful consume permits only its single send. Recovery never requires empty inventory or an unused key. The sole success inventory after consumption is one exact issue with matching durable binding and current authorization. The application owns the clock, policy reader, this predicate and durable consume/read callbacks. The replay uses actual local Git publications and durable SQLite. A receipt has no authority.

## Narrow execution

Delegate to DraftIssuer for intent matching, issuance marker, dispatch and observe, and Backlog for exact lookup. Factor private visibility checks into small Host methods, preserving existing defaults. A private per-operation Host specialization admits only explicit repository private=false with visibility=public and Project public=true. Retain exact identity, push/update, open, field and completeness checks. Restrict effects to the exact derived draft issue POST, generated title and marker. Do not export a public Host factory. Restrict issue reads to complete inventory and exact detail. Treat malformed identifiers including booleans as invalid.

Use the stable draft semantic key for a single atomic Host.claim. Bind its stored request digest to the grant, actual reservation, claim token and exact ordinary request digest. Never key exclusivity on a changing token or expiry. Recheck scope, empty prior and authorization before consumption. Require successful durable consumption and matching readback, revalidate scope, empty prior and current authority immediately before the single send. Drift after consumption strands the claim safely. This is a cooperative exclusive fixture, with no atomic remote conditional create guarantee. The exchange must never retry or redirect writes.

Accept only a singleton exact marker with matching durable binding. Require agreement of list and detail on positive number and database ID, nonempty node, exact actor, repository URL, generated title and body, excluding PRs. Validate current scope and authorization again before returning success. Unrelated rows, ambiguity, partial reads, mismatched or missing proof fail closed. A timeout can leave the operation uncertain. Resume observes only, with zero writes even if evidence is temporarily hidden. If creation never occurred after consumption, remain pending. Never infer success from POST alone.

## Boundary

Prove one installed parent through file-only Git and local simulated transport with a dropped response, fresh-process recovery and negative controls. Publish redacted evidence, pinned builds, claim and effect counts. No production access, live pilot, new story, migration or adoption completion. Reviews are user-selected direct sessions independent of provider. No harness adapters in this change.
Story at intake
---
schema: "aitm.story/v0"
id: 1447
title: "[Defect] Issue one public pilot parent through the installed draft issuer"
kind: "defect"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1447"
parent: null
rank: 120
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:49Z"
updated: "2026-12-25T03:32:57Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Defect] Issue one public pilot parent through the installed draft issuer

Blocks #1402 · P0 · Rank 120 · M · Estimate 4 agent-hours

## Failure

The adapted #1249 operator binds the private disposable Host. Its repository and Project checks reject the approved public pilot shape before issue creation.

## Smallest deliverable

Bind the existing draft issuance interface to one approved synthetic parent intent, exact public disposable pair, actor, policy, prior state and expiry. Preserve the private fixture default. Consume one durable claim before any send. The owner’s public pilot direction supersedes the earlier private target preference. Use the existing observation and claim contracts.

## Independent acceptance

In an isolated transport test through installed Core, lose the response after one create and restart. Recover the exact issue by observation with zero resends. Reject a foreign target, visibility drift, expired grant, or duplicate match. Show the claim and redacted receipt.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop at one draft identity. No child issuance, production access, global visibility switch, new coordinator framework or live writes. Hosted corroboration belongs to the separately authorized integration window. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [ ] Grok XPR accepted the exact story design.
- [ ] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Backlog publication only. No live execution or cutover authority.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
Owner authorized execution using direct formal review as follows
# Direct review sessions · adopted 25 December 2026

Owner decision for #1447. Direct formal sessions replace the old tool requirement. This supersedes the broker recovery prerequisite in the earlier review notes for this work. No registration, installation of the legacy tool, activation, hook or broker receipt is required. Keep all independent delivery gates and prior records.

A user selects a type, installed harness, model and effort for each role, including a responding collaborator when needed, and directs AITM to connect. The procedure is independent of harness or provider. Adapter choices are deferred. No automatic connection is claimed in this manual pilot. The named reviewer in this story is a user selection. Preserve all nonsecret session collateral here on planning. Use session aliases instead of raw runtime identifiers. Keep provider transport metadata private. No confidential review content may be omitted silently.
## Session selection

Before requesting review, show the effective choices and their source. Reuse explicit owner selections. Ask only for missing choices that affect the outcome. Record type, owning story, subject, purpose, exact revision, requested provider, model and effort per participant, and who owns each role. Allow a user to reverse the roles before launch. A coordinator may assemble evidence but cannot issue a reviewer's verdict. If an existing author session cannot change models, select an appropriately configured collaborator or stop. Never silently substitute a model or effort. Record reported settings separately from requested settings and flag any gap.

| Type | Participants |
|---|---|
| SAR | One selected worker from the author's provider family performs self-assessment. No independent approval credit. |
| SPR | Author or responding collaborator and reviewer in distinct sessions of the same provider family. |
| XPR | Author or responding collaborator and reviewer in distinct sessions and provider families. Check independence against the actual author and all implementers, even when another agent handles responses. |

In a pair, designate the reviewer who inspects and decides and the responder who evaluates findings, edits within scope and returns evidence. Track additional advisers separately. If a reviewer becomes an implementer, obtain fresh independent review. A supplemental session cannot replace a mandated level or named reviewer. For #1447 use Grok 4.7 High as reviewer in separate design, plan and PR-head XPR sessions. The two document verdicts precede implementation.

## Planning record

Use .aitm/stories/<bucket>/<owner-id>/<kind>/reviews/<session-key>/ on planning. Use design or plan for documents and source for code. Include the owner ID, kind, level, UTC start and a unique suffix in the key. For example, the #1447 design path begins .aitm/stories/014/1447/design/reviews/1447-design-xpr-. Record the owning story in every manifest, even if the artifact lives elsewhere. Link each session from the story checklist and review index. Keep an explicit predecessor reference on a replacement.

- Save the selection, roles, session aliases, scope, acceptance criteria, instructions, exact request and input packet with attachments, original path, base commit, content digests and timestamps. For code capture repository, PR, base, head, tree, reviewed diff and verification evidence.
- Keep every round's original publishable reviewer response, finding IDs, author response, disposition, changed bytes or reproducible patch, new digest, reviewer decision, model and effort observations, timing and costs. Mark unavailable values unknown. Record failed launches, interruptions, recovery, rejected and superseded attempts.
- Keep document import files together using the existing portable manifest, numbered patches starting at 000 and paired reviewer and author responses starting at 1. Use the source-review schema for code. Keep supplementary collateral beside the import bundle. Verify replay and identity mapping before claiming Core validation. Manual evidence carries declared-manual assurance only.
- Checkpoint each round on planning. Verify the committed inventory and hashes by readback. Keep prior rounds intact. Link the final evidence commit from the checklist. Never count a local scratch folder as durable delivery.

## Public repository handling

Prepare publishable inputs before dispatch. Never commit credentials, authentication material, raw provider session identifiers or private transcripts in plaintext. Use stable aliases and preserve required confidential originals in an encrypted attachment in the session folder only with approved recipients and verified recovery. Never store keys there. If safe retention is unavailable, keep originals private and mark publication incomplete. Do not claim a redacted copy is the original.

## Decision and recovery

Only the designated reviewer can explicitly accept the exact final revision after all findings are accounted for and closed. Keep the decision and its original evidence together. Require independent checks for stale revisions, role conflicts and missing rounds. Preserve applicable CI, SAR, verification and merge requirements. A change invalidates acceptance for that artifact. Each review has 20 rounds, one initial attempt and at most one recovery. After interruption verify the last completed exchange before sending again. An unknown outcome stays unresolved. An accepted review closes. A newly opened review has its own allowance.

Supersede the legacy tool requirement for covered sessions. No peer-review installation, registration, activation, broker, hooks, native receipt or invocation is required. Preserve prior evidence and existing registrations. Do not convert prior advisory conversations into formal credit. Validate the first direct session against the actual evidence rules before claiming the process works end to end.
Pinned baseline and measurements
3.13.9 (main, Oct 28 2025, 12:02:14) [Clang 20.1.4 ] 0.2.0 0.1.0
Scope(repository='example/aitm-m2-524-fixture', repository_id=42, project='project', project_number=25, actor_id=7, fields=(('Status', 'Status-id'), ('Actual', 'Actual-id'), ('Cost', 'Cost-id'), ('Actual coverage', 'Actual coverage-id'), ('Cost coverage', 'Cost coverage-id'), ('Owner revision', 'Owner revision-id')), project_title='AITM M2 524 disposable qualification') False repository-public
Scope(repository='example/aitm-m2-524-fixture', repository_id=42, project='project', project_number=25, actor_id=7, fields=(('Status', 'Status-id'), ('Actual', 'Actual-id'), ('Cost', 'Cost-id'), ('Actual coverage', 'Actual coverage-id'), ('Cost coverage', 'Cost coverage-id'), ('Owner revision', 'Owner revision-id')), project_title='AITM M2 524 disposable qualification') True project-unavailable
d754b461a62c2da719061593c3fc184888f0d984d00da66e8f04fceef3aaefee  host.py
58f21c867e5b442ec388a667a6497620c7f2f24cd2c2f00ec87e8067deac6211  issuance.py
6e4f18296ef863700c62fa825507134bd2e3fe8cb203d2d53ee0e99dac78461e  backlog.py
Installed provider compared byte for byte to trunk 2e44bea8fac4004538df67af75165fa7d4291ba1 for these modules. Under sandbox-exec deny network*, isolated Python -IB, test_host.Exchange and scope(), project.public=True, set repo.private to False then True with matching visibility. Host.check() raised Unavailable as above before any issue create.
Implementation at 2e44bea8fac4004538df67af75165fa7d4291ba1
"""Opt-in Core identity port for one approved shared root or plan entry in a disposable scope."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import ClassVar

from aitm_core.models.identity import DraftSource
from aitm_core.models.plan_entry import PlanEntrySource
from aitm_core.providers.backlog import (
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
)
from aitm_core.providers.identity import DispatchClaim, DispatchObservation

from .backlog import INVALID, Backlog
from .host import Host, Unavailable
from .source import digest


@dataclass(frozen=True, slots=True)
class _Issuer(ABC):
    """Opt in through installed Core main for a single scoped invocation.

    Core owns the published reservation and claim. The coordinator must pin
    the target, provide complete reads and a durable, atomic Host.claim that
    consumes each key once before sending. The exchange must never retry POST.
    Missing evidence can leave a claim pending indefinitely.
    """

    host: Host
    approved: GraduationIntent
    active: Callable[[], bool]

    namespace: ClassVar[str]

    @abstractmethod
    def _accepts(self, intent: GraduationIntent) -> bool: ...

    def allows(self, intent: GraduationIntent) -> bool:
        return (
            intent.issuer == self.issuer
            and intent.shared
            and self._accepts(intent)
            and intent.delivery_target is not None
            and intent.delivery_target.repository == self.host.scope.repository
            and self.approved.model_copy(update={"operation_id": intent.operation_id})
            == intent
            and self.active() is True
        )

    @property
    def issuer(self):
        return Backlog(self.host).issuer

    def dispatch(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> IdentityResult:
        return self._issue(reservation, claim, send=True)

    def observe(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> DispatchObservation:
        return DispatchObservation(
            claim=claim.token, result=self._issue(reservation, claim, send=False)
        )

    def _issue(self, reservation, claim, *, send):
        intent = reservation.intent
        scope = self.host.scope
        backlog = Backlog(self.host)
        if not (
            self.allows(intent)
            and reservation.key == intent.source.semantic_key == claim.key
            and claim.generation == 1
            and claim.prior is None
            and claim.origin_digest is None
        ):
            return IdentityResult(reservation=reservation, status="unsupported")

        key = digest(
            [
                f"github.{self.namespace}/v1",
                scope.project,
                scope.actor_id,
                reservation.model_dump(mode="json"),
                claim.token,
            ]
        )
        marker = f"<!-- aitm.{self.namespace}/v1 {key} -->"
        try:
            self.host.check()
            ref = backlog._find(marker)
            if send and ref is None:

                def claim_once(key, request):
                    return self.active() is True and self.host.claim(key, request)

                replace(self.host, claim=claim_once)._effect(
                    self.namespace + ":" + reservation.key,
                    "POST",
                    f"repos/{scope.repository}/issues",
                    dict(
                        title=f"AITM {intent.kind} {reservation.key[:12]}", body=marker
                    ),
                )
                ref = backlog._find(marker)
            if ref is not None:
                return IdentityResult(
                    reservation=reservation, status="issued", issue=ref, evidence=(key,)
                )
        except (Unavailable, OSError, *INVALID):
            # Even a timeout may follow a successful create. Only observe on resume.
            pass
        return IdentityResult(
            reservation=reservation, status="uncertain", evidence=("observe-only",)
        )


@dataclass(frozen=True, slots=True)
class DraftIssuer(_Issuer):
    """Bind draft_issuer for graduate and graduate resume."""

    namespace = "draft"

    def _accepts(self, intent: GraduationIntent) -> bool:
        return (
            intent.parent is None
            and isinstance(intent.source, DraftSource)
            and intent.finalization is None
        )


@dataclass(frozen=True, slots=True)
class PlanEntryIssuer(_Issuer):
    """Bind plan_entry_issuer for decompose and graduate resume."""

    namespace = "plan-entry"

    def _accepts(self, intent: GraduationIntent) -> bool:
        finalizer = intent.finalization
        return (
            isinstance(intent.source, PlanEntrySource)
            and intent.parent == intent.source.parent
            and intent.kind in ("story", "defect")
            and finalizer is not None
            and finalizer.kind == "core.graduation.plan-entry"
            and finalizer.version == 1
        )
"""Scoped GitHub exchange for disposable provider qualification."""

import re
import time
from collections.abc import Callable
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from math import ceil

from .source import digest, positive

FIELDS = {
    "Status": "SINGLE_SELECT",
    "Actual": "NUMBER",
    "Cost": "NUMBER",
    "Actual coverage": "TEXT",
    "Cost coverage": "TEXT",
    "Owner revision": "TEXT",
}
CONFIG = """query Configuration($owner:String!, $number:Int!){
 user(login:$owner){projectV2(number:$number){id title public closed viewerCanUpdate
 fields(first:100){pageInfo{hasNextPage} nodes{
 ... on ProjectV2FieldCommon{id name dataType}
 ... on ProjectV2SingleSelectField {options{id name}}
 }}}}}"""


@dataclass(frozen=True)
class Scope:
    """Trusted coordinator pins, separate from submitted requests."""

    repository: str
    repository_id: int
    project: str
    project_number: int
    actor_id: int
    fields: tuple[tuple[str, str], ...]
    project_title: str = "AITM M2 524 disposable qualification"

    def __post_init__(self):
        if (
            not re.fullmatch(r"[A-Za-z0-9-]+/aitm-m2-524-[a-z0-9-]+", self.repository)
            or not all(
                map(positive, (self.repository_id, self.project_number, self.actor_id))
            )
            or not self.project
            or len(self.fields) != len(FIELDS)
            or set(dict(self.fields)) != set(FIELDS)
            or len({v for k, v in self.fields if v}) != len(FIELDS)
        ):
            raise ValueError("Require exact disposable repository and field pins")


class Failure(Exception):
    """Transport supplies status and normalized retry headers only."""

    def __init__(self, status, headers):
        super().__init__("GitHub request failed")
        self.status = status
        self.headers = headers


class Unavailable(RuntimeError):
    def __init__(self, reason, delay=None):
        super().__init__(reason)
        self.reason = reason
        self.delay = delay


def check(condition, reason="scope-mismatch"):
    if not condition:
        raise Unavailable(reason)


def _failure(error):
    h = error.headers
    if (
        error.status == 429
        or "retry-after" in h
        or (error.status == 403 and h.get("x-ratelimit-remaining") == "0")
    ):
        try:
            seconds = (
                int(h["retry-after"])
                if "retry-after" in h
                else ceil(int(h["x-ratelimit-reset"]) - time.time())
            )
        except (KeyError, ValueError, TypeError):
            return Unavailable("throttled", 60 if error.status == 429 else None)
        return Unavailable("throttled", max(1, seconds))
    return Unavailable(
        {401: "denied", 403: "denied", 404: "missing", 422: "unsupported"}.get(
            error.status, "unavailable"
        )
    )


@dataclass(frozen=True)
class Host:
    scope: Scope
    exchange: Callable
    claim: Callable

    def _call(self, method, path, data=None):
        try:
            return self.exchange(method, path, data)
        except Failure as error:
            raise _failure(error) from None
        except (OSError, TimeoutError, ValueError):
            raise Unavailable("unavailable") from None

    def repository(self):
        row = self._call("GET", "repos/" + self.scope.repository)
        check(row["id"] == self.scope.repository_id, "repository-id")
        check(row["full_name"] == self.scope.repository, "repository-name")
        check(row["private"] is True, "repository-public")
        check(row["archived"] is False, "repository-archived")
        return row

    def read(self, suffix):
        return self._call("GET", f"repos/{self.scope.repository}/{suffix}")

    def query(self, query, **variables):
        result = self._call("POST", "graphql", dict(query=query, variables=variables))
        check(not result.get("errors") and result.get("data"), "graphql-unavailable")
        return result["data"]

    def check(self):
        row = self.repository()
        check(
            self._call("GET", "user")["id"] == self.scope.actor_id
            and row["permissions"]["push"] is True,
            "denied",
        )
        project = self.query(
            CONFIG,
            owner=self.scope.repository.split("/")[0],
            number=self.scope.project_number,
        )["user"]["projectV2"]
        check(
            project
            and project["title"] == self.scope.project_title
            and project["id"] == self.scope.project
            and project["public"] is False
            and project["closed"] is False
            and project["viewerCanUpdate"] is True,
            "project-unavailable",
        )
        check(project["fields"]["pageInfo"]["hasNextPage"] is False, "partial-fields")
        fields = {
            f["name"]: f for f in project["fields"]["nodes"] if f["name"] in FIELDS
        }
        for key, identifier in self.scope.fields:
            check(
                sum(f["name"] == key for f in project["fields"]["nodes"]) == 1
                and fields[key]["id"] == identifier
                and fields[key]["dataType"] == FIELDS[key],
                "field-mismatch-" + key,
            )
        return fields

    def _effect(self, key, method, path, data, *, conditional=None):
        """Claim before dispatch. A consumed key authorizes readback only."""
        self.check()
        request = digest(
            [self.scope.repository_id, self.scope.project, method, path, data]
        )
        if conditional is not None:
            # A conditional transport receives no generic HTTP dispatch authority.
            check(method == "COMPARE" and path == "housekeeping")
            return conditional(key, request)
        check(self.claim(key, request) is True, "already-claimed")
        return self._call(method, path, data)


_active = ContextVar("github_provider")


@contextmanager
def configured(provider):
    token = _active.set(provider)
    try:
        yield provider
    finally:
        _active.reset(token)


def current():
    try:
        return _active.get()
    except LookupError:
        raise Unavailable("host-unbound") from None


# Separate schema for controlled metrics boards. GitHub's unconditional
# GraphQL mutations do not implement the required transactional port.
METRICS_FIELDS = {
    "Estimate": "NUMBER",
    "Estimate basis": "TEXT",
    "Metrics state": "TEXT",
    "Report revision": "TEXT",
    **{
        metric + suffix: kind
        for metric in ("Actual", "Agent Effort", "Cost")
        for suffix, kind in (("", "NUMBER"), (" coverage", "TEXT"), (" basis", "TEXT"))
    },
}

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
    def _find(self, marker):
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
Codex accepts F1–F3. Step 3 will specify the stable semantic key independently of the bound digest and both checks around consumption. Steps 2 and 4 will exercise unrelated inventory with zero sends and distinguish installed negative controls from provider tests. The installed evidence will include all story rejects, provenance and effort.
