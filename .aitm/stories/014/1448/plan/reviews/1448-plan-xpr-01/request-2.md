Formal direct XPR for kburson/aitm #1448, plan only, round 2. Independent reviewer Grok 4.7 High. Codex author and responder. Evaluate the complete target SHA-256 96a90d2aeecce71f0d4f9fc6aecd14a82ffe8b01b66758bf14f4a404a69740a1 supplied below. No tools or delegation. Identify material correctness, scope or evidence issues. Decide independently. Return Markdown under 500 words with explicit ACCEPT or REVISE naming kind and digest, open finding IDs with actionable reasons or explicitly none. Accept only if all material findings resolved. Do not require actual implementation at document stage.
TARGET START
# #1448 · Implementation plan for design cc6f1b2da4efc322b2220ddf3a32d97baad1df76ca73b98d7a6f0b11c6f8aede

1. Pin trunk 721d09fd50702ac5f7df43372734320aef3b369e and the installed writer-helper baseline. Obtain separate direct Grok 4.7 High acceptances for exact design and plan, verify durable planning records, admission, current ownership and unchanged base before implementation. Use codex/1448-reader. Stop at four agent-hours including reviews or on a required unsupported read. No new stories, production reads, credential expansion or writer changes.
2. Start red with isolated packages/aitm-github/tests/test_projection_reader.py. Inject a populated query, independently pinned Grant and Scope, viewer, authorization, issuer record lookup and verifier fakes. Drive Core verified. Exercise one valid receipt plus each binding, policy, actor, expiry and publication mismatch, substituted item or issue, stale revision, wrong option/field, malformed numeric IDs, query errors, duplicates, missing and incomplete data, reader equal to writer, forged signature, missing or conflicting receipt, wrong request digest, mid-read revocation or receipt replacement. Assert only the fixed query with pinned variable, zero mutations and no cached acceptance.
3. Add packages/aitm-github/src/aitm_github/projection_reader.py. Implement resolve, active, receipt, authenticate and observe with exact validated grant and complete binding equality in Backlog. Require a distinct pinned authenticated viewer and trusted issuer independent of writer. Derive the one expected acknowledgement from the existing operator Admit payload, Projection.stages and SET payloads for empty prior, pending Owner revision, Status Backlog and final Owner revision. Compare canonical bytes, digest of all four ordered requests and detached signature via injected independent verifier. Require one durable record before and after readback. Use a single fixed read query for item, viewer, public Project, Issue, repository and complete two-field values per design. Fail closed on malformed, unavailable or ambiguous evidence. No changes to Core, transport credentials, existing operators or writers.
4. Run provider suite, lint, formatting and external call guard. Build offline wheels and check installed imports. Use file-only Git and network denial. Rehearse with installed graduate resume on an isolated published synthetic parent from the #1447 fixture method. Capture the actual Core Binding while returning no grant. Check pending project-backlog for the exact operation. Independently prepare populated fixture data, canonical four-payload digest and durable acknowledgement with a separate test issuer signing key. Pin a distinct simulated authenticated viewer. Verify installed rejection for substituted item, stale revision, missing receipt, incomplete response, writer-signed evidence, self-viewer and incorrect digest. Require verified publication, unchanged Backlog and pending action for each refusal. Accept the exact match, require only the projection pending action to disappear, then repeat with stale evidence to prove no sticky credit. Count zero reader writes, check read-only evidence and unchanged Git tips. Preserve sanitized replay, failing baseline, build hashes, inputs, counts and measured effort. Never publish secrets or claim hosted access.
5. Open one PR into trunk, pin head and tree, record SAR, all applicable CI and trusted verification. Obtain separate formal Grok 4.7 High XPR on the passing PR head, retaining each round on planning. Revalidate on drift. Merge only after gates pass. Verify landed tree, sign retrospective with cost coverage, reconcile issue, linked PR and Project, and release story resources. Keep #1402 open.

## Required details for steps 2–4

- Red cases explicitly include one extra foreign field, truncated fieldValues, unpinned viewer, archived item, closed Project, non-public repository and Project. Route the new test file through the candidate Core job in .github/workflows/github-provider.yml alongside other candidate-only tests because the private legacy pin ad86ece8 lacks projection_recovery. Preserve existing coverage. Include this routing in PR review.
- Implement observe using the new fixed item-ID query without calling _read. Convert malformed input, failed reads, verification errors and dependency exceptions into false or None on rejection. No exception should escape the reader and suppress the pending result.
- Build all four stored payload objects in memory as comparison data only. Never call the operator writer or submit Admit or SET. Digest those ordered objects with the existing digest function, separately from the final Owner revision, and verify the detached signature over canonical acknowledgement bytes with the independent issuer verifier. Count any attempted mutation as a write and fail on any nonzero count.
- Capture Core's actual binding first. Continue only when binding.namespace == str(grant.repository) == str(scope.repository_id), with repository name, public visibility and numeric pins verified and grant.binding equal on every field to the captured publication. If incompatible, record the boundary and stop. Leave Core at wheel SHA-256 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14.
TARGET END
Design reference
# #1448 · Independent Backlog acknowledgement

## Scope

Supply one opt-in GitHub implementation of Core ProjectionReader to installed main on graduate resume. No Core, writer, issuer, credential, permission, default registration or lifecycle changes. A disconnected populated fixture proves the contract. Empty metadata and the existing writer helper cannot establish acknowledgement. No hosted or production reads, new story or #1402 completion. Reviews use user-selected direct sessions independent of provider.

## Trust and binding

The trusted operator supplies a frozen, independently approved Core Grant and disposable Scope, the positive independent reader account ID, current authorization check, read-only issuer evidence source and signature verifier, and authenticated read-only query exchange. Never source authority from the writer, command, receipt or observation. Scope pins the public fixture repository name and numeric ID, user Project ID, number and title, writer actor and fields. Require the reader to differ from the granted writer. Only the operator has authority to bind a distinct issuer verification key and the authenticated transport. A malicious operator or falsified trusted transport is outside the contract. Never accept a caller-supplied success flag or use an issuance claim as acknowledgement.

Resolve only exact equality of the entire validated published Binding including issue, operation, source, routing, transaction, policy, workflow and publication, in backlog with project-backlog action. Validate repository and namespace, actor, Project, Status field, issue node, item and Backlog option against the pinned scope and grant. Recheck active authorization and expiry before and after observation. Core verified also checks current publication and expiry. Unknown, revoked or unavailable evidence keeps the action pending.

## Durable evidence

Independently reconstruct the existing isolated operator's four ordered request payloads. Use Admit with Project and issue node followed by the three SET stages from Projection.stages for the bound publication, issue, operation and item, empty prior, Status Backlog and pinned option. Compute the expected final Owner revision and canonical digest of the ordered payloads using the existing digest function. These are data for comparison only. Never dispatch them.

Require one durable issuer record containing canonical Core Acknowledgement bytes and detached signature. Check exact validated grant including writer, expected digest and expected revision and authenticate the exact bytes with the independently pinned issuer verifier. Reject missing, ambiguous, malformed, substituted or writer-signed evidence. Re-read and authenticate current durable evidence around live readback. No cached positive decision. Each verification must obtain fresh facts.

## Current observation

Use one fixed GraphQL query with only the pinned item ID as variable, through a separate read-only port. Require a complete successful response including the authenticated viewer's numeric ID, exact item ID and unarchived state, open public Project coordinates, Issue type, issue node and number, repository name, numeric ID and public visibility. Require a complete fieldValues connection without pagination, exactly the two expected values in this narrow fixture, with typed fields, exact IDs, names, Status option ID and Backlog name, and final Owner revision text. Reject missing data, errors, truncation, duplicate or foreign values, malformed IDs including boolean numbers, and all mismatches. Unsupported richer fixtures stay unverified. No REST metadata fallback.

Only a complete current match produces Observation. Core remains responsible for clearing the returned pending action after all checks. The operation and Backlog lifecycle history remain unchanged. No eligibility shortcut, write method, automatic retry or status transition. This is point-in-time verification under cooperative control, with no atomic remote lock. Reverify before relying on the result.

## Proof

Exercise installed Core on an isolated published parent, with independently signed test evidence, populated query fixture and separate viewer. Verify exact pending action on rejection and removal on success, then invalidate a fact and require pending again. Count reader writes and compare publication tips. Synthetic credentials and responses establish isolated behavior only.

## Exact acceptance rules

- The approved grant and published binding must satisfy str(grant.repository) == binding.namespace == str(scope.repository_id). The binding repository is the pinned owner/name. No alternate decimal spellings.
- Build the published story from the exact GitHub issuer, issue number and publication commit. Use the bound operation and project-backlog action. The final Owner text from Projection.stages equals digest of the list containing the publication dump, action dump, item ID and edits consisting solely of the Status and pinned Backlog option pair. Acknowledgement.revision and the live Owner text must both equal this value. Independently, request_digest equals digest of the four ordered payload objects including queries and variables, starting with Admit, then SET pending Owner, SET Status, SET final Owner.
- Substituted item, stale revision, missing receipt, incomplete response and writer self-attestation each leave exactly project-backlog:<operation> pending. One current match returns Observation with the validated grant, complete true and revision equal to final Owner text. It removes that pending action. Invalidate a previously accepted fact and the exact action must be pending again. Record zero reader writes and unchanged publication tip throughout the disconnected proof.
Story at intake
---
schema: "aitm.story/v0"
id: 1448
title: "[Defect] Verify Backlog acknowledgement through a separate Project reader"
kind: "defect"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1448"
parent: null
rank: 130
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:50Z"
updated: "2026-12-25T03:32:57Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Defect] Verify Backlog acknowledgement through a separate Project reader

Blocks #1402 · P0 · Rank 130 · M · Estimate 3 agent-hours

## Failure

The bot read empty public Project metadata through REST. That does not authenticate a populated issue, item, field value or the writer’s receipt. The prior continuous replay supplied synthetic authority.

## Smallest deliverable

Use the existing projection reader contract to check one published binding against an independent authenticated observation and the durable acknowledgement. Match issue, item, field, option, actor grant, request digest and revision.

## Independent acceptance

With an isolated populated fixture, accept one current acknowledgement. Reject a substituted item, stale revision, missing receipt, incomplete response and writer self-attestation. Confirm a pending operation stays in Backlog until verified. Count zero reader writes.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop if the available read transport cannot establish the required facts. No token expansion, production reads, writer changes or status shortcuts. A hosted populated read remains a separate milestone check. An unavailable observation is a failed check. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [ ] Grok XPR accepted the exact story design.
- [ ] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Backlog publication only. No live execution or cutover authority.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
Owner authorized execution using direct formal review as follows
# Direct review sessions · adopted 25 December 2026

Owner decision for #1448. Direct formal sessions replace the old tool requirement. This supersedes the broker recovery prerequisite in the earlier review notes for this work. No registration, installation of the legacy tool, activation, hook or broker receipt is required. Keep all independent delivery gates and prior records.

A user selects a type, installed harness, model and effort for each role, including a responding collaborator when needed, and directs AITM to connect. The procedure is independent of harness or provider. Adapter choices are deferred. No automatic connection is claimed in this manual pilot. The named reviewer in this story is a user selection. Preserve all nonsecret session collateral here on planning. Use session aliases instead of raw runtime identifiers. Keep provider transport metadata private. No confidential review content may be omitted silently.
## Session selection

Before requesting review, show the effective choices and their source. Reuse explicit owner selections. Ask only for missing choices that affect the outcome. Record type, owning story, subject, purpose, exact revision, requested provider, model and effort per participant, and who owns each role. Allow a user to reverse the roles before launch. A coordinator may assemble evidence but cannot issue a reviewer's verdict. If an existing author session cannot change models, select an appropriately configured collaborator or stop. Never silently substitute a model or effort. Record reported settings separately from requested settings and flag any gap.

| Type | Participants |
|---|---|
| SAR | One selected worker from the author's provider family performs self-assessment. No independent approval credit. |
| SPR | Author or responding collaborator and reviewer in distinct sessions of the same provider family. |
| XPR | Author or responding collaborator and reviewer in distinct sessions and provider families. Check independence against the actual author and all implementers, even when another agent handles responses. |

In a pair, designate the reviewer who inspects and decides and the responder who evaluates findings, edits within scope and returns evidence. Track additional advisers separately. If a reviewer becomes an implementer, obtain fresh independent review. A supplemental session cannot replace a mandated level or named reviewer. For #1448 use Grok 4.7 High as reviewer in separate design, plan and PR-head XPR sessions. The two document verdicts precede implementation.

## Planning record

Use .aitm/stories/<bucket>/<owner-id>/<kind>/reviews/<session-key>/ on planning. Use design or plan for documents and source for code. Include the owner ID, kind, level, UTC start and a unique suffix in the key. For example, the #1448 design path begins .aitm/stories/014/1448/design/reviews/1448-design-xpr-. Record the owning story in every manifest, even if the artifact lives elsewhere. Link each session from the story checklist and review index. Keep an explicit predecessor reference on a replacement.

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
Installed writer helper _read, requested I1, returned node other, no receipt or independent viewer. Values returned: {'Status': 'backlog', 'Owner revision': 'stale'}
Metadata-only input has no issue, item, field values or authenticated receipt. Existing helper is not a ProjectionReader.
8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14  aitm_core-0.1.0-py3-none-any.whl
fff89dc19806922127f8cef9ca00dc9a73977cc18162e969e72018abf9c19afa  aitm_github-0.2.0-py3-none-any.whl
Network denied, Python 3.13.9 -IB. Core projection_recovery.py and GitHub project.py matched trunk 721d09fd50702ac5f7df43372734320aef3b369e byte for byte.
Pinned Core contract and provider at 721d09fd50702ac5f7df43372734320aef3b369e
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
    def _projection_pending(
        self, record: GraduatedRecord, snapshot: Snapshot, policy: PolicySnapshot
    ) -> tuple[str, ...]:
        """Recover the committed obligation. Never dispatch from an observation."""
        repo = self.installation.repository
        intent = record.intent
        source = intent.source
        assert source is not None
        action = f"project-backlog:{intent.operation_id}"
        path = _record_path(record.operation)
        marker = graduation_path(source)
        origin = repo.record_origin(snapshot, marker)
        raw = repo.read_blobs(snapshot.tree, (path,))[path]
        if raw is None or repo.record_origin(snapshot, path) != origin:
            raise GraduationConflict("Graduation publication cannot be verified.")
        stored = _Record.model_validate_json(raw)
        command = stored.command
        if (
            repo.parent(origin) != stored.base
            or command.operation_id != record.operation
            or command.local != LocalOutcome.COMPLETED
            or command.pending.count(action) != 1
        ):
            raise GraduationConflict("Graduation obligation does not match its record.")
        reader = self.projection_reader
        if reader is None or not intent.shared:
            return command.pending
        number = record.issue.number
        stream = story_event_path(number)
        original = repo.read_blobs(origin.tree, (stream,))[stream]
        current = repo.read_blobs(snapshot.tree, (stream,))[stream]
        if not original or not current or not current.startswith(original):
            raise GraduationConflict("Graduation stream is missing or changed.")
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
            return command.pending
"""Sparse, explicitly triggered Project v2 projection of published Core state."""

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from math import isfinite

from aitm_core.providers.backlog import ActionKey, ActionResult, PublishedStory

from .host import FIELDS, Unavailable, check
from .source import digest

ITEM = """query Item($id:ID!){node(id:$id){... on ProjectV2Item{
project{id} content{... on Issue{id number repository{databaseId}}}
fieldValues(first:100){pageInfo{hasNextPage} nodes{
... on ProjectV2ItemFieldSingleSelectValue{optionId field{... on ProjectV2FieldCommon{id}}}
... on ProjectV2ItemFieldTextValue{text field{... on ProjectV2FieldCommon{id}}}
... on ProjectV2ItemFieldNumberValue{number field{... on ProjectV2FieldCommon{id}}}
}}}}}"""
SET = """mutation Set($project:ID!,$item:ID!,$field:ID!,$value:ProjectV2FieldValue!){
 updateProjectV2ItemFieldValue(input:{projectId:$project,itemId:$item,fieldId:$field,value:$value}){projectV2Item{id}}}"""
CLEAR = """mutation Clear($project:ID!,$item:ID!,$field:ID!){
    item: str
    before: tuple[tuple[str, str | float], ...]
    status: str | None = None
    metrics: tuple[Metric, ...] = ()

    def stages(self, fields):
        state = dict(self.before)
        check(
            len(state) == len(self.before) and set(state) <= FIELDS.keys() and self.item
        )
        check(len({m.name for m in self.metrics}) == len(self.metrics))
        edits = []
        if self.status is not None:
            options = [
                o["id"] for o in fields["Status"]["options"] if o["name"] == self.status
            ]
            check(len(options) == 1, "unknown-status")
            edits.append(("Status", options[0]))
        for m in self.metrics:
            value = m.number()
            coverage = m.name + " coverage"
            edits.extend(
                [(coverage, "Pending"), (m.name, value), (coverage, m.coverage)]
            )
        check(edits, "empty-update")
        revision = digest(
            [self.publication.model_dump(), self.action.model_dump(), self.item, edits]
        )
        steps = [(None, None, state.copy())]
        for key, value in [(OWNER, "pending-" + revision), *edits, (OWNER, revision)]:
            if state.get(key) == value:
                continue
            if value is None:
                state.pop(key, None)
            else:
                state[key] = value
            steps.append((key, value, state.copy()))
        return steps


def _read(host, item, issue):
    node = host.query(ITEM, id=item)["node"]
    check(node and node["project"]["id"] == host.scope.project)
    content = node["content"]
    check(
        content
        and content["id"] == issue["node_id"]
        and content["repository"]["databaseId"] == host.scope.repository_id
        and content["number"] == issue["number"]
    )
    values = node["fieldValues"]
    check(values["pageInfo"]["hasNextPage"] is False, "partial-item")
    keys = {v: k for k, v in host.scope.fields}
    state = {}
    for entry in values["nodes"]:
        key = keys.get(entry.get("field", {}).get("id"))
        if key:
            check(key not in state)
            state[key] = entry[
                {"TEXT": "text", "NUMBER": "number", "SINGLE_SELECT": "optionId"}[
                    FIELDS[key]
                ]
            ]
    return state


class Projector:
    """latest() reads independently approved publication, action and prior values."""
            matches = [
                i for i, (_, _, expected) in enumerate(steps) if state == expected
            ]
            check(matches, "manual-edit")
            for i in range(max(matches) + 1, len(steps)):
                name, value, expected = steps[i]
                variables = dict(
                    project=host.scope.project, item=plan.item, field=fields[name]["id"]
                )
                if value is not None:
                    kind = {
                        "SINGLE_SELECT": "singleSelectOptionId",
                        "NUMBER": "number",
                        "TEXT": "text",
                    }[FIELDS[name]]
                    variables["value"] = {kind: value}
                data = dict(query=CLEAR if value is None else SET, variables=variables)
                check(self.latest() == plan, "stale")
                check(_read(host, plan.item, issue) == steps[i - 1][2], "manual-edit")
                try:
                    host._effect(
                        f"field:{steps[-1][2][OWNER]}:{i}",
Existing operator membership and acknowledgement format (isolated replay)
ADD = """mutation Admit($project:ID!,$content:ID!){
 addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}"""


def membership(w, b, node):
    """One membership attempt. Independent observation must supply the item ID."""
    subject(w, b)
    key = "admit:" + digest([w.scope.project, node])
    payload = dict(query=ADD, variables=dict(project=w.scope.project, content=node))
 grant=Grant(binding=b,actor=7,repository=42,issue_node='N1',project='project',item='I1',field='Status-id',option='backlog',expires=int(time.time())+7200)
 if phase=='grant':
  (folder/'grant').write_text(grant.model_dump_json())
  sys.exit(0)
 grant=Grant.model_validate_json((folder/'grant').read_bytes())
 sends=[json.loads(v) for v, in db.execute('select payload from sends order by rowid')]
 assert len(sends)==4 and current()
 raw=Acknowledgement(grant=grant,revision=rev,request_digest=digest(sends)).model_dump_json()
Codex accepts F1–F3. Require namespace preflight, data-only request reconstruction, exact signature validation and the missing rejection tests. Explicitly route these tests to candidate Core because the private legacy pin lacks the protocol.
