Formal direct XPR for kburson/aitm #1449, plan only, round 2. Independent reviewer Grok 4.7 High. Codex author and responder. Evaluate the complete target SHA-256 bac1d0c8d0e1770cc1abef0946611977f18d89423d83e5a705a449831c2cb958 supplied below. No tools or delegation. Identify material correctness, scope or evidence issues. Decide independently. Return Markdown under 500 words with explicit ACCEPT or REVISE naming kind and digest, open finding IDs with actionable reasons or explicitly none. Accept only if all material findings resolved. Do not require actual implementation at document stage.
TARGET START
# #1449 · Implementation plan for design bdb7790147100a5cf781e23c6ce15b73390309da27612c15b0ca4ac7c02afbbd

1. Pin trunk 015952247f60df364ec27e60d2c59425c1088642. Preserve the installed Live.prepare_send hold. Require separate formal direct Grok 4.7 High acceptances of the exact design and plan and remote evidence readback before any code, tests or configuration. Recheck current ownership, base and ordinary admission. Use codex/1449-pilot. Stop at four agent-hours including reviews. No new stories, live actions, closure of fixture issues, new receipts or additional fields.
2. Start red with isolated packages/aitm-github/tests/test_status_repair.py using injected fakes and published child-shaped events. Cover already-correct zero sends, one exact SET, dropped reply and fresh instance, repeated recovery, prior or version drift, conflicting or missing claim, active competitors, writer identity, grant expiry, changed native stream, wrong issue, ambiguous read, unchanged version, interruption after consume, stale pre-send and post-publication views. Require holds and no repeat send. Run this new test in the candidate Core lane of .github/workflows/github-provider.yml alongside test_projection_reader.py because the legacy pin lacks the contract. Preserve all previous coverage.
3. In projection_reader.py share #1448 strict observation checks for the two pins without changing signed acceptance. Expose a raw repair read with fixed item query including updatedAt, exact Owner revision, complete public target and separate viewer checks. No writer observation as proof. Add status_repair.py with a frozen operator grant and explicit single operation. Validate the published child bytes against pinned hash and revision, Core fold and exact binding fields. Require decimal namespace, Backlog state, no transitions, bound policy, workflow, operation, transaction and repository. Derive Backlog from native state and pinned option. Require current independent authorization, writer and exclusive window throughout.
4. Implement stable target/publication claim key and separate digest over the whole repair grant and exact SET payload. No claim with pinned current Backlog and version is a verified no-op. For pinned Dev only, compare independently before and after successful durable consume and readback. Restrict the non-retrying transport to one Status SET. Require fresh Backlog with changed item version on recovered or successful send. A consumed claim is observe-only. Hold on unavailable evidence, prior drift, digest conflicts or ambiguity. Publish deterministic before, intended, observed and claim evidence through an operator-supplied expected-tip port. Verify exact evidence-only successor, unchanged native stream, current grant, same ledger and identical independent Status/version after publication. Support replay of only that exact publication. No GitHub atomicity claim.
5. Run provider tests, lint, formatting and external call guard. Build offline wheels and verify installed imports under network denial. Verify #1437 ledger tip 5304e95b51a161a103947ea1e9456f2754accb1c, child 2 publication 3e507f8bf7538b3b36c03f04513341c77f543fb7 and event SHA-256 5fe66c794e341129cdbfccaf87260da80879796999ba1d8307390bdf7ea39ac8. Use disconnected Git copies rooted there, file-only Git, independent simulated reader and fresh synthetic authority. Use durable SQLite unique claims committed before simulated mutation. Persist one change then lose the response and terminate the process. Restart on the same ledger, reconcile, publish real local evidence by Git compare-and-swap, verify again and replay. Assert one claim and one SET total. Prove already correct with zero sends and hold on drift, ambiguous read, competitors and missing authority. Retain exact build, inputs, prior, intended, observed and final state, publication and effect counts, failures and effort on planning. Do not modify original history.
6. Open one PR to trunk. Record clean head and tree, SAR and all applicable CI. Obtain separate direct Grok 4.7 High acceptance for the exact passing head including workflow routing. Run trusted verification on the accepted tree. Revalidate drift, merge after all gates, compare landed tree, sign retrospective, reconcile linked PR, issue and Project and retain all review rounds. Leave #1402 open.

For steps 3–5, compare the raw Status option ID, unchanged Owner revision text and item updatedAt timestamp as distinct fields. Only updatedAt is the item version. Follow the three admissible paths in the revised design and hold on every other combination.

## Mandatory claim and reader separation

P1. The frozen repair grant extends the Core grant. Store the canonical provider digest over the Core Grant with full Binding, disposable Scope, independent reader and writer IDs, exclusive window identity and expiry, original publication revision, child event SHA-256, approved prior option ID and exact name, approved raw updatedAt, pinned Dev and mapped Backlog option IDs and exact names, and the exact Status SET query and variables. The stable claim key uses only target coordinates and original publication, excluding caller, renewal, prior and version. Replacing any authorization pin must never confer another send. Test changed pins with the existing claim.

P2. Use a separate raw Status record containing option ID, exact option name, Owner revision text and updatedAt for all repair reads including the no-op, pre-SET recheck, recovery and post-publication check. The repair requires no acknowledgement receipt and cannot clear any pending Core action. Preserve receipt, authenticate, observe and verified exclusively for signed Backlog acknowledgement. Keep the signed predicate Backlog-only, with no updatedAt requirement. Test that a pinned Dev response allowed for raw comparison still fails signed verification and that a correct raw no-op uses no receipt.
TARGET END
Design reference
# #1449 · One interrupted Status repair

## Boundary

The installed Live observer refuses automatic repair. Keep that behavior, all existing writers, registration and Core unchanged. Add an explicit GitHub provider operation for one public disposable plan-entry child at its published Backlog graduation, exercised only against an isolated transport. The only permitted mismatch is an approved Dev option in place of Backlog. No generic setter, other fields, transitions, receipt issuance, closure or hosted work. Direct review participants are user selections, independent of provider.

## Authority

A trusted operator pins a fresh synthetic repair authorization, separate from the expired historical credentials. Pin the entire validated Core Grant and Binding, disposable Scope, distinct reader and writer IDs, exact publication and child stream SHA-256, approved prior Status option and item revision, and Dev and Backlog mapping. Pin one unexpired single-writer window. The operator supplies independent current authorization for that entire repair, authenticated writer identity, a check that there are no competing writers, complete independent reads and a non-retrying single-field transport. Never source these pins from the command, observed mismatch or writer. Checks are cooperative. A GitHub atomic conditional update is unavailable. Unknown competing writers or loss of exclusivity require a hold.

The trusted publication reader supplies the exact committed child event bytes at the pinned Git revision and checks currency. Fold with Core reducers. Require a validated plan-entry child graduation for the exact repository, issue, transaction, source intent, policy and workflow, matching nonterminal initial Backlog state and no lifecycle transitions. Require exact binding and namespace. Derive the intended option only by mapping that published Backlog state via the authorized mapping. No requested desired value. Check the evidence and authority again at consumption, dispatch and verification.

## Independent read

Reuse #1448 BacklogReader's active grant and fixed query validation. Factor a narrow raw Status observation sharing its viewer, public Project, repository, issue, item, field, option and Owner revision checks, adding item updatedAt for versioned comparison. Require exactly two complete typed values with the expected Owner revision derived from the published projection. Accept only the pinned Dev or Backlog pair. Preserve the existing signed acknowledgement path unchanged. Raw Status evidence cannot discharge a Core pending action. No new acknowledgement or receipt authority.

## One effect

Use a stable claim key over immutable target coordinates and original publication, independent of caller, renewal and observed version. Bind the stored digest to full authorization including exact prior and version, publication evidence and the exact single SET request. Use the same durable consume-once and lookup convention as issuance. The operator owns one atomic persistent ledger with authoritative reads across processes. No replacement ledger, claim expiry reset or implicit retry.

- No claim and already correct at the exact approved Backlog prior and version means zero sends. A mismatch requires the exact authorized Dev prior and version. Any unapproved drift holds.
- With no claim, independently recheck prior, current publication, grant, expiry, writer and exclusivity before atomic consumption. Require fresh success, matching durable readback and the same checks again immediately before the sole Status SET. Never trust a response as proof. Timeout or interruption can leave an unresolved claim.
- With a consumed claim, require the exact digest and observe only. Require a complete independent Backlog read with changed version from the approved Dev prior. Hold on unchanged prior, conflicting evidence, ambiguous readback or missing authority. A consumed but unsent operation may remain pending indefinitely. No force overwrite.

## Publication and restart

After verified readback, publish deterministic repair evidence through an injected expected-tip operation. Retain the approved before, intended option, exact observed state and claim binding. Use a single evidence-only child commit on an isolated copy of the original publication. Permit idempotent recovery of that exact successor only. Require fresh verification of the published evidence, parent and unchanged native stream, authority, ledger and the same independent observed value and version again after publication. Final drift is a hold without another send. Return the verified result only then. Publication checks and effect claims are separate. The isolated proof uses the actual #1437 child 2 history and new synthetic facts. It cannot close #1402.

## Exact repair observation

The separate raw record contains Status option ID, Owner revision text and item version. Item version always means the raw item updatedAt timestamp. It is never the Owner revision. This raw read is separate from observe and verified and cannot clear pending work. The only accepted IDs are distinct, the mapped Backlog ID for published Backlog and the pinned Dev ID. Both require their exact corresponding names. In every path the Owner revision must equal the unchanged published projection revision.

- No claim and approved Backlog prior require mapped Backlog at the pinned item version. No consumption or SET.
- No claim and approved Dev prior require pinned Dev at the pinned item version. Recheck grant, expiry, writer and exclusivity. Consume exactly once, check durable binding, recheck prior and authority, then issue the one mapped Backlog SET without retry.
- Matching consumed claim for approved Dev requires mapped Backlog with item version different from the pinned Dev version, exact durable digest and current authority. Observe only, then publish the evidence and independently recheck the same record.
- All other combinations hold. This includes unchanged item version after a claimed send, a third option, changed Owner revision, missing or ambiguous readback and conflicting claim. No resend, overwrite or release of a stranded claim.
Story at intake
---
schema: "aitm.story/v0"
id: 1449
title: "[Defect] Recover one interrupted Project field repair without a duplicate write"
kind: "defect"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1449"
parent: null
rank: 140
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:51Z"
updated: "2026-12-25T03:32:57Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Defect] Recover one interrupted Project field repair without a duplicate write

Blocks #1402 · P0 · Rank 140 · M · Estimate 4 agent-hours

## Failure

The #1437 fixture began with matching fields. The live observer holds when repair is required. An interrupted repair has no demonstrated end-to-end recovery through that path.

## Smallest deliverable

For one synthetic Status mismatch under the bounded pilot single-writer rule, derive the intended value from published native evidence. Check the prior value, exact grant and other writers before a single claimed effect. Verify independently afterward and again after publication. Use #1437’s published child fixture with a deliberate prior Status mismatch and the same claim and observation conventions as issuance. Reuse the separate reader for verification. Receipt issuance remains outside this repair.

## Independent acceptance

In isolation, prove zero sends for an already correct value. Inject a lost response after one change, restart and reconcile without resending. Hold on drift, ambiguous readback or missing authority. Retain evidence for before, intended, observed and final state.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop after one field. No generic setter, force overwrite, fabricated atomicity, other fields, closure or live operation. Preserve default refusal outside the approved case. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [ ] Grok XPR accepted the exact story design.
- [ ] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Backlog publication only. No live execution or cutover authority.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
Owner authorized execution using direct formal review as follows
# Direct review sessions · adopted 25 December 2026

Owner decision for #1449. Direct formal sessions replace the old tool requirement. This supersedes the broker recovery prerequisite in the earlier review notes for this work. No registration, installation of the legacy tool, activation, hook or broker receipt is required. Keep all independent delivery gates and prior records.

A user selects a type, installed harness, model and effort for each role, including a responding collaborator when needed, and directs AITM to connect. The procedure is independent of harness or provider. Adapter choices are deferred. No automatic connection is claimed in this manual pilot. The named reviewer in this story is a user selection. Preserve all nonsecret session collateral here on planning. Use session aliases instead of raw runtime identifiers. Keep provider transport metadata private. No confidential review content may be omitted silently.
## Session selection

Before requesting review, show the effective choices and their source. Reuse explicit owner selections. Ask only for missing choices that affect the outcome. Record type, owning story, subject, purpose, exact revision, requested provider, model and effort per participant, and who owns each role. Allow a user to reverse the roles before launch. A coordinator may assemble evidence but cannot issue a reviewer's verdict. If an existing author session cannot change models, select an appropriately configured collaborator or stop. Never silently substitute a model or effort. Record reported settings separately from requested settings and flag any gap.

| Type | Participants |
|---|---|
| SAR | One selected worker from the author's provider family performs self-assessment. No independent approval credit. |
| SPR | Author or responding collaborator and reviewer in distinct sessions of the same provider family. |
| XPR | Author or responding collaborator and reviewer in distinct sessions and provider families. Check independence against the actual author and all implementers, even when another agent handles responses. |

In a pair, designate the reviewer who inspects and decides and the responder who evaluates findings, edits within scope and returns evidence. Track additional advisers separately. If a reviewer becomes an implementer, obtain fresh independent review. A supplemental session cannot replace a mandated level or named reviewer. For #1449 use Grok 4.7 High as reviewer in separate design, plan and PR-head XPR sessions. The two document verdicts precede implementation.

## Planning record

Use .aitm/stories/<bucket>/<owner-id>/<kind>/reviews/<session-key>/ on planning. Use design or plan for documents and source for code. Include the owner ID, kind, level, UTC start and a unique suffix in the key. For example, the #1449 design path begins .aitm/stories/014/1449/design/reviews/1449-design-xpr-. Record the owning story in every manifest, even if the artifact lives elsewhere. Link each session from the story checklist and review index. Keep an explicit predecessor reference on a replacement.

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
Original #1437 child 2 3e507f8bf7538b3b36c03f04513341c77f543fb7 5fe66c794e341129cdbfccaf87260da80879796999ba1d8307390bdf7ea39ac8 workflow_id='aitm-delivery' revision='f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7' state_id='backlog' label='Backlog' terminal=False capability=None
Installed Live.prepare_send, synthetic pages only, observed Observation(value='dev', version='80665e2dff0af832c583beeb258b656387102c716a342a1635c83b0a2c4ec9e1', complete=True) desired backlog, Hold: repair status on #2 manually with authorization and re-read before resuming
8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14  aitm_core-0.1.0-py3-none-any.whl
fd21042dadbac772aebf0b1b8c8ae4c974ca0b83035bc2aded27f81ba76d8493  aitm_github-0.2.0-py3-none-any.whl
Python 3.13.9 -IB network denied. Original records tip 5304e95b51a161a103947ea1e9456f2754accb1c matches #1437 ledger. Exact child publication is its ancestor. Original grants expired, no reuse for authority.
Current provider and Core at 015952247f60df364ec27e60d2c59425c1088642
"""Read-only evidence for one published public disposable Backlog projection."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from time import time

from aitm_core.models.config import BacklogIssuer
from aitm_core.providers.backlog import ActionKey, IssueRef, PublishedStory
from aitm_core.providers.projection_recovery import (
    Acknowledgement,
    Binding,
    Grant,
    Observation,
)

from .host import Scope
from .project import OWNER, SET, Projection
from .source import digest, positive

QUERY = """query BacklogItem($id:ID!){
 viewer{databaseId}
 node(id:$id){... on ProjectV2Item{
  id isArchived project{id number title public closed}
  content{__typename ... on Issue{id number repository{databaseId nameWithOwner visibility}}}
  fieldValues(first:100){totalCount pageInfo{hasNextPage} nodes{
   __typename
   ... on ProjectV2ItemFieldSingleSelectValue{
    optionId name field{... on ProjectV2FieldCommon{id name}}}
   ... on ProjectV2ItemFieldTextValue{
    text field{... on ProjectV2FieldCommon{id name}}}
  }}
 }}
}"""

# The operator's original request bytes are comparison data only.
_ADMIT = """mutation Admit($project:ID!,$content:ID!){
 addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}"""


def _expected(scope: Scope, grant: Grant) -> Acknowledgement:
    b = grant.binding
    issuer = BacklogIssuer(
        backlog="github",
        backlog_repository=b.repository,
        numbering_namespace=b.namespace,
    )
    publication = PublishedStory(
        issue=IssueRef(issuer=issuer, number=b.issue), planning_commit=b.publication
    )
    action = ActionKey(operation_id=b.operation, action_id=b.action)
    projection = Projection(publication, action, grant.item, (), status="Backlog")
    steps = projection.stages(
        {"Status": {"options": [{"name": "Backlog", "id": grant.option}]}}
    )
    fields = dict(scope.fields)
    requests = [
        dict(
            query=_ADMIT,
            variables=dict(project=grant.project, content=grant.issue_node),
        )
    ]
    for name, value, _ in steps[1:]:
        kind = "text" if name == OWNER else "singleSelectOptionId"
        requests.append(
            dict(
                query=SET,
                variables=dict(
                    project=grant.project,
                    item=grant.item,
                    field=fields[name],
                    value={kind: value},
                ),
            )
        )
    return Acknowledgement(
        grant=grant, revision=steps[-1][2][OWNER], request_digest=digest(requests)
    )


def _matches(response, scope: Scope, viewer: int, ack: Acknowledgement) -> bool:
    grant = ack.grant
    data = response["data"]
    node = data["node"]
    project = node["project"]
    issue = node["content"]
    repo = issue["repository"]
    values = node["fieldValues"]
    rows = values["nodes"]
    owner = dict(scope.fields)[OWNER]
    return (
        "errors" not in response
        and positive(data["viewer"]["databaseId"])
        and data["viewer"]["databaseId"] == viewer
        and node["id"] == grant.item
        and node["isArchived"] is False
        and project["id"] == grant.project
        and project["public"] is True
        and project["closed"] is False
        and project["title"] == scope.project_title
        and positive(project["number"])
        and project["number"] == scope.project_number
        and issue["__typename"] == "Issue"
        and issue["id"] == grant.issue_node
        and positive(issue["number"])
        and issue["number"] == grant.binding.issue
        and repo["nameWithOwner"] == scope.repository
        and repo["visibility"] == "PUBLIC"
        and positive(repo["databaseId"])
        and repo["databaseId"] == grant.repository
        and values["pageInfo"]["hasNextPage"] is False
        and positive(values["totalCount"])
        and values["totalCount"] == 2
        and type(rows) is list
        and len(rows) == 2
        and dict(
            __typename="ProjectV2ItemFieldTextValue",
            field=dict(id=owner, name=OWNER),
            text=ack.revision,
        )
        in rows
        and dict(
            __typename="ProjectV2ItemFieldSingleSelectValue",
            field=dict(id=grant.field, name="Status"),
            optionId=grant.option,
            name="Backlog",
        )
        in rows
    )


@dataclass(frozen=True)
class BacklogReader:
    """Operator-injected ProjectionReader. The operator independently pins
    the writer grant, distinct authenticated reader, and issuer verifier.
    Records must return all current durable (body, signature) pairs for the
    grant. Only the issuer's key is trusted. Never wire writer callbacks here.
    """

    scope: Scope
    grant: Grant
    viewer: int
    authorized: Callable[[Grant], bool]
    records: Callable[[Grant], Sequence[tuple[bytes, bytes]]]
    verify: Callable[[bytes, bytes], bool]
    read: Callable[[str, dict], dict]

    def resolve(self, binding: Binding) -> Grant | None:
        if self.active(self.grant) and self.grant.binding == binding:
            return self.grant
        return None

    def active(self, grant: Grant) -> bool:
        try:
            b = grant.binding
            return (
                type(grant) is Grant
                and Grant.model_validate(grant) == self.grant == grant
                and b.state == "backlog"
                and b.repository == self.scope.repository
                and str(grant.repository)
                == b.namespace
                == str(self.scope.repository_id)
                and grant.actor == self.scope.actor_id
                and positive(self.viewer)
                and grant.actor != self.viewer
                and grant.project == self.scope.project
                and grant.field == dict(self.scope.fields)["Status"]
                and self.authorized(grant) is True
                and grant.expires > time()
            )
        except Exception:
            # A failed authority dependency must leave installed recovery pending.
            return False

    def receipt(self, grant: Grant) -> Acknowledgement | None:
        try:
            if not self.active(grant):
                return None
            expected = _expected(self.scope, grant)
            ((body, signature),) = self.records(grant)
            if (
                type(body) is bytes
                and type(signature) is bytes
                and signature
                and body == expected.model_dump_json().encode()
                and self.verify(body, signature) is True
            ):
                return expected
        except Exception:
            return None
        return None

    def authenticate(self, receipt: Acknowledgement) -> bool:
        return type(receipt) is Acknowledgement and self.receipt(self.grant) == receipt

    def observe(self, grant: Grant) -> Observation | None:
        try:
            ack = self.receipt(grant)
            if ack is None:
                return None
            response = self.read(QUERY, {"id": grant.item})
            if (
                _matches(response, self.scope, self.viewer, ack)
                and self.authenticate(ack)
                and self.active(grant)
            ):
                return Observation(grant=grant, revision=ack.revision, complete=True)
        except Exception:
            return None
        return None
"""Read-only recovery of an externally acknowledged graduation projection."""

from collections.abc import Callable
from time import time
from typing import Annotated, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.config import Oid
from aitm_core.models.events import DIGEST

Text = Annotated[str, Field(pattern=r"^\S+$")]
Number = Annotated[int, Field(gt=0)]


class _Fact(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, revalidate_instances="always"
    )


class Binding(_Fact):
    routing: DIGEST
    repository: Text
    namespace: Text
    issue: Number
    source: DIGEST
    operation: Text
    transaction: Text
    publication: Oid
    policy: DIGEST
    workflow: DIGEST
    state: Text
    action: Literal["project-backlog"] = "project-backlog"


class Grant(_Fact):
    binding: Binding
    actor: Number
    repository: Number
    issue_node: Text
    project: Text
    item: Text
    field: Text
    option: Text
    expires: Number


class Acknowledgement(_Fact):
    grant: Grant
    revision: Text
    request_digest: DIGEST


class Observation(_Fact):
    grant: Grant
    revision: Text
    complete: bool


class ProjectionReader(Protocol):
    """Trusted installed authority independent of caller and identity provider."""

    def resolve(self, binding: Binding) -> Grant | None:
        """Look up the authorized mapping for this exact publication."""
        ...

    def active(self, grant: Grant) -> bool: ...
    def receipt(self, grant: Grant) -> Acknowledgement | None: ...
    def authenticate(self, receipt: Acknowledgement) -> bool:
        """Verify request digest and exact durable acknowledgement at the issuer."""
        ...

    def observe(self, grant: Grant) -> Observation | None:
        """Read authenticated current coordinates and revision without writing."""
        ...


def verified(
    reader: ProjectionReader, binding: Binding, current: Callable[[], bool]
) -> bool:
    grant = reader.resolve(binding)
    if (
        type(grant) is not Grant
        or Grant.model_validate(grant).binding != binding
        or str(grant.repository) != binding.namespace
        or grant.expires <= time()
        or reader.active(grant) is not True
    ):
        return False
    ack = reader.receipt(grant)
    if (
        type(ack) is not Acknowledgement
        or Acknowledgement.model_validate(ack).grant != grant
        or reader.authenticate(ack) is not True
    ):
        return False
    live = reader.observe(grant)
    return (
        type(live) is Observation
        and Observation.model_validate(live).grant == grant
        and live.complete
        and live.revision == ack.revision
        and current()
        and reader.active(grant) is True
        and grant.expires > time()
    )
class Live:
    get: object
    scope: object
    actor: int
    owner: str
    number: int
    item: int
    issue: str
    bindings: object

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
        if self.observe(scope, delta.target) != delta.prior:
            raise Hold("stale target")
        # No Project item setter qualifies an atomic compare against this observation.
        raise Hold(
            f"repair {delta.target.field} on #{delta.target.story} manually with authorization and re-read before resuming"
        )
        first = validate_envelope(original.splitlines(keepends=True)[0])
        life = fold(current.splitlines(keepends=True), core_reducers()).domains[
            "lifecycle"
        ]
        graduation = life.graduation
        state = graduation.initial_state
        if (
            first.type != "core.story.graduated"
            or first.story != number
            or first.operation_id != record.operation
            or first.policy_digest != policy.source.digest
            or graduation.source_intent != intent.operation_id
            or graduation.source_id != source.identity
            or graduation.source_digest != source.digest
            or graduation.issue != f"github:{intent.issuer.backlog_repository}#{number}"
            or state.revision != record.workflow_digest
            or state.revision != load_profile(policy).source.digest
            or state.terminal
            or life.transitions
        ):
            return command.pending
        binding = ProjectionBinding(
            routing=sha256(
                self.installation.routing.model_dump_json().encode()
            ).hexdigest(),
            repository=intent.issuer.backlog_repository,
            namespace=intent.issuer.numbering_namespace,
            issue=number,
            source=source.semantic_key,
            operation=intent.operation_id,
            transaction=record.operation,
            publication=origin.revision,
            policy=policy.source.digest,
            workflow=state.revision,
            state=state.state_id,
        )

        def current_publication() -> bool:
            refreshed = self.policy()
            return (
                refreshed.policy is not None
                and refreshed.policy.revision == policy.revision
                and refreshed.policy.source.digest == policy.source.digest
                and self.snapshot(refreshed) == snapshot
            )

        try:
            if not projection_verified(reader, binding, current_publication):
                return command.pending
        except (OSError, ValueError, RuntimeError):
Codex accepts P1 and P2. Enumerate every input to the grant digest and stable key. Restrict all repair decisions to the separate raw record, with explicit regression tests preserving signed Backlog verification.
