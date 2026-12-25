Formal direct XPR kburson/aitm #1457 plan round 1. Independent Grok 4.7 High reviewer, Codex author/responder. No tools or delegation. Assess exact plan SHA256 393938606fd8515a22da458ec1e85e97712682485900529e8e8e59d306175e05 below for material correctness, evidence and scope. Decide independently. Return ACCEPT or REVISE naming kind and exact digest, open finding IDs with reasons or explicitly none, under 400 words. Require all material findings closed. Document reviews precede implementation. Evidence reviews assess whether reported outcomes including any hold are justified.
TARGET START
# #1457 · Minimum implementation and #1402 forecast

[Revised design](../design/configured.md) · [Original evidence](results.md) · [Parent plan](../../1455/plan/delivery.md). Revision proposal only. Baseline trunk de361838e013d515e5b03465ed770abb936ccf3c and planning 66fb3b0785b12f97ed5a9bf7c51039efb5b6a79e. Keep earlier artifacts intact. Run only after required approvals. Use the parent plan's common controls. No new stories or dependencies.

## Reuse and gaps

Core cli/app.py accepts scoped draft and plan-entry issuers. issuance.py already supports claim-based observation and backlog.py has parent edge reconciliation. The installed host.py still filters names, checks private visibility and binds six fixed fields. adoption.py routes signoff through Terminal and special-cases a repository and Project. project24.py embeds identities. live_housekeeping.py refuses a field send after reading the prior value. No complete configured writer with terminal advance, confirmation and recovery was found. The #1457 test reached admission classes only. The 25 December Project GraphQL read returned Status and Disposition but neither Cost coverage nor Owner revision. Do not enable the entire fixed project.py projection by deleting checks.

## Ordered work and incremental estimates

1. **Prove feasibility first, 0.5 h.** Re-pin both refs, selected interpreter, wheels, launcher and actual imports. Check remaining cumulative budget from recorded effort before work. Trace installed selection through Core and provider for each effect. Identify the concrete dispatch, claim, recovery and signed readback functions. Verify the supported closure condition and required field list against a current schema observation. Test first unsupported send and closure on copies with no network. If an indispensable capability is unavailable within remaining time, stop with its exact reason before coding. Do not treat a mock coordinator as production support.
2. **Bind one configuration, 0.75–1 h.** Start with isolated failing tests. Reuse the committed repository policy and operator-supplied provider bindings. Validate per-repository identity, remote, branches, project and operation-specific mapping and accounts. In host.py, adoption.py and the binding lookup used by the selected route, replace customer and pilot predicates with the single configured check. Keep fixtures explicit. Verify isolation of two configurations in one installation. Absent configuration, account mismatch, wrong remote, stale field or option, expired grant, permission denial or wrong prior state must produce zero writes. Include primary and separate bot with no fallback.
3. **Issue and publish, 0.75–1.25 h.** Connect both installed issuers, existing Git publication, Backlog.edge and the minimum GraphQL membership and field operations. Use projection_reader.py and status_repair.py only where their contracts match. Keep identity and signature validation. Confirm a durable pre-send claim per mutation, a fresh signed read after each effect, and no writes on already-correct state. Preserve existing manual PR operations.
4. **Complete the path, 1–1.5 h.** Bind the same configured authority to terminal preparation, advance, probe and confirmation. Supply only missing transport operations within the reviewed scope. Recheck signed subject or issuance identity, operation, intent digest, prior value, actor, policy, destination and expiry at each send. Use conditional effects where required. For explicitly approved reconstructible projections only, rehearse exclusive writer, suppressed competing writers, immediate prior check, independent after-read and post-publication audit. Never rely on that exception for issue closure. Refuse incomplete or stale child evidence, missing receipts and ambiguous outcomes.
5. **Qualify and review, 1–1.75 h.** Require owner-designated useful non-bootstrap intake before subject rehearsal. Recheck both subjects against the live graph, independent of #1402, #1455 and their gated wave, all dependencies satisfied, exactly one unfinished required leaf and any other descendants complete with current evidence. Use isolated copies, network denied, fresh synthetic authority, external transport fakes only. Exercise configured parent issuance and verified Dev before any leaf effect, child issuance and link, membership, fields, Git publication, transitions, leaf delivery and parent aggregation. Verify fourteen ordered checks plus terminal validation for each. Drop replies at each mutation boundary and restart. Require one logical effect, no uncertain resend, ambiguous holds, independent signed Git and GraphQL readback, no outside writes and no pending effects on success. Retain inputs, hashes, actual effects, timing, independent replay, limitations and exact result XPR under #1457. For any code PR require candidate tests, authenticated CI and verifier, SAR and independent passing Grok 4.7 High XPR on the exact head before manual merge. Recheck landing and replay affected checks on the installed build. Renew review of changed targets.

**4–6 additional active agent-hours** for the complete route assuming the existing interfaces suffice. This includes qualification and review. It is an engineering estimate, not a commitment. The 4 h cumulative limit includes earlier active work. Prior usage is incomplete. The low end already consumes a fresh allowance. Treat execution as on hold pending owner resolution of the cap. No automatic extension or split. Any need for a new coordinator, provider mechanism, changed guarantees or expanded scope invalidates this estimate. Return the specific gap. Keep unrelated discoveries unranked and independent.

## Remaining #1402 work

The forecast starts after this replan. It excludes previous effort and external waits. It depends on owner amendment replacing the separate hosted disposable cycle with exact disconnected rehearsal and one real delivery. The existing #1402 criterion still applies until explicitly changed. Without the amendment this is not a complete estimate. If a safety property cannot be rehearsed offline, stop.

| Existing record | Remaining proof | Active hours |
|---|---|---:|
| #1456 | Approve the two additive historical observations tested on copies, repeat full conversion and recovery with the one superseded edge removed, review | 0.5–1 |
| #1457 | Configured installed route above | 4–6 |
| #1458 | Only after both pass, signed approval, freeze, restore proof, frozen recheck, separate historical approval and declaration changes as needed, expected-tip activation and independent verification | 2–3 |
| #1459 | Installed parent start and leaf delivery overhead including manual PR gates and live readback | 3–4 |
| #1460 | Verify descendants, aggregate parent, signed handoff | 2–3 |
| #1455 and #1402 | Reconcile evidence, costs and remaining criteria for ordinary acceptance | 0.5–1 |
| Total before feature implementation | | 12–18 |

Allow 3–4 additional hours only if the owner later chooses the small blocker-preview feature discussed in [the comparison](subject-options/assessment.md). That example totals 15–22. No feature is selected or authorized. Do not count the feature's PR gates twice. No change to #1260. Keep the existing live target, single-writer, activation and subject approvals separate. Retain all prior native evidence requirements. No automatic closure.
TARGET END
Owner requests a replan only against the attached product requirements and a minimum credible incremental estimate to deliver #1402. No execution, budget expansion, acceptance amendment, board edits or new dependencies. Assess this revision as a planning artifact, not implementation proof. Challenge cost assumptions, conflicts and avoid extending scope. The 4h hard stop stands. Previous hold remains evidence. Direct formal review with 20 rounds per artifact.
# AITM product architecture requirements

Owner direction recorded 25 December 2026 under [product #1](../story.md). Use these requirements when designing, planning, implementing and reviewing AITM. They supersede conflicting assumptions in earlier proposals and pilot procedures. They describe intended product behavior. They grant no permission to run a deployment or change a user's resources.

## What ships

AITM is an open-source, freely distributable toolkit for agentic software delivery. Users can install it in a repository or on their machine. No AITM-hosted service or vendor account is required. A user can run an individual tool, compose a pipeline, or configure a complete delivery workflow. Local Git use does not require a hosted provider.

**Ship useful tools with no customer configuration.** A clean installation includes a foundation of reusable guards and actions and a configurable state machine. It contains no credentials, preselected accounts, repository paths, owners, URLs, repository IDs, project IDs, field IDs or special cases for the maintainers' infrastructure. Examples and test fixtures cannot become active defaults. An unconfigured installation makes no repository or board changes.

## What the user supplies

The user selects repository paths and remotes, planning and code branches, the backlog provider, the target project and field mappings where applicable. Keep project choices separate across repositories, including when they share one machine installation.

The user supplies credentials through their own local or runtime credential mechanism. Keep secrets out of the distribution, committed project configuration, logs and review evidence. Support a user-selected primary account and a separately configured secondary bot account for GitHub. Select the intended account for each operation. If a required identity is missing, stop without silently substituting another account. Carry this model into future GitLab support through its adapter.

The configured destination and the selected account's permissions both constrain each hosted operation. A credential may reach more than one project. Check the actual destination against the user's configuration before writing. Respect provider permissions, configured workflow rules and explicit operational approvals. Never grant or deny access because a repository happens to be AITM's own, or because its name matches a pilot pattern.

## How workflows are built

| Source | What the user can compose |
| --- | --- |
| Built in | The standard guards and actions supplied with AITM |
| Third party | Installable guards and actions that implement the AITM SDK |
| Local | Scripts defined by the user in their repository or local environment |

Use consistent input, output, result and error-reporting contracts across all three sources. A guard evaluates a condition and explains its decision. An action performs a defined operation and reports its result. Keep decisions separate from writes. Users configure states, transitions, guards, actions, enforcement and parameters. Changing the workflow sequence should normally require configuration alone. Keep provider-specific behavior in adapters. Preserve operation identity and reconcile uncertain effects before retrying.

## Checks for designers and reviewers

- Can an unrelated team install the same build, select its own repositories, accounts and project, and use it without editing product code?
- With no configuration, a wrong destination or a missing required account, does the tool avoid writes? Can the configured, permitted operation actually succeed?
- Can a user combine a built-in guard, a third-party SDK action and a local script without modifying the engine?
- Can AITM use its own toolkit through exactly the same configuration and provider interfaces as another team? Keep pilot restrictions in isolated fixtures. A successful fixture alone cannot establish real delivery.

Apply the relevant checks to the work in scope. These requirements do not add a new backlog dependency, mandate implementing every extension now, or replace exact design, plan and PR reviews. Record a conflict explicitly before proposing an exception.

See [workflow composition](2026-12-25-composable-sdlc.md), [SDK work](../../../012/1238/story.md) and [installed extension integration](../../../014/1438/story.md).
# #1455 · Use installed AITM for one real delivery

## Outcome

One useful non-bootstrap story and its parent complete their first cycle in kburson/aitm. Installed commands produce the records. Independent reads confirm the same result on planning, GitHub and Project 24. A closed issue, configured guard list, manually set status or simulation cannot substitute. This enhancement supplies evidence to #1402. It does not automatically close or amend that epic.

## Five bounded outcomes

1. **Prepare history.** Use installed migration on disconnected copies of current planning and trunk. Account for every input, preserve legacy evidence and relationships and fence all 52 existing issuance reservations plus additions. Verify repeatable prediction, interruption recovery and byte-equivalent restoration. Deliver a reproducible reviewed candidate with no unresolved mandatory blocker. A dry-run summary alone fails.
2. **Permit only the intended operation.** Qualify the smallest supported route for native issuance, publication, closure and Project updates with a fresh, scoped writer and independent authenticated reader. The current terminal refuses real sends. Keep that default. Require explicit authorization for each exact subject, prior value, operation, signed intent, policy, actor and expiry. Rehearse the real path under network denial with durable claims, dropped replies, restart, stale and unauthorized refusals. Never resend an uncertain mutation.
3. **Activate only after both pass.** Require separate explicit owner authorization, fresh pins, verified backup and restore, drained writers, a repeated frozen inventory and a reviewed recovery procedure. Publish only at the expected tip. Verify the selected installation, store, policy, history, repository and Project independently before release. Stop on drift. Preserve both histories and recover forward after publication.
4. **Deliver the story.** Select and approve genuine work independent of this epic and its downstream wave before activation. Require live authority separately. Start its parent first. Use one reviewed manual PR with exact CI, current head XPR and verified landing. Verify delivery and independent readback.
5. **Deliver the parent.** Reject missing or stale child evidence. Recheck current child results and all required descendants. Complete the aggregate and produce the signed acceptance package, including costs, links and remaining limits.

For each subject require fourteen ordered passing results by identifier and phase plus separate mandatory terminal validation, authoritative publication receipts, current signed independent observations and no pending effects. Test incomplete close before irreversible effects and prove recovery on copies. Use GraphQL to manage Project 24. No operational shortcuts or fault injection in production. No fresh disposable platform, generic automation, repeat cycle or automated PR work.

## Limits

One through five are delivery obligations. Use disconnected rehearsals in place of a separate hosted pilot for this enhancement only. Respect inherited release restrictions pending any necessary explicit amendment. A safety property requiring unavailable hosted proof stops activation. At four active agent-hours per child or the first infeasible requirement, preserve the evidence and return the affected scope to the owner. A hold is never delivery. Keep discoveries as unprioritized independent requests with no dependency edges. No automatic budget extension.
## 20 · Enable authorized real delivery

3–4 h. No predecessor. Identify one eligible non-bootstrap parent with one useful leaf independent of #1402, #1455 and the gated wave. Both subjects must individually be independent of #1402, #1455 and the gated wave, with neither epic eligible as a subject. Require a closeable parent with exactly one unfinished required leaf, all other required descendants complete with current evidence and all dependencies satisfied for both. Test this predicate on the proposed intake and against the live graph and identify an owner-designated pair before subject operations. Reserve creation for authorized installed issuance. No fabricated work. Trace installed entry points for parent draft, plan entry, Project membership, fields, publication, transitions and close through the configured GitHub adapter. Account for each effect and independent reader. Check existing supported routes first. Keep the default real-target refusal. If a narrow supported implementation is feasible within the cap, limit changes to the selected route, with no global switch or bypass. Stop if no safe route fits.

On disconnected copies exercise the actual installed path with fake external transport only, exact repository and Project coordinates, separate writer and authenticated signing reader. Require signed, expiring, operation-specific authority bound to actor, subject or stable issuance identity, expected prior state, intent digest, policy and destination. Refuse wrong or expired bindings, stale observations and missing grants before send. Persist claims before dispatch. Drop replies after effects, restart and recover by independent observation. Prove one effect each, no uncertain resend, hold ambiguous observations and zero writes when already correct. Exercise missing proof before close. Verify signed receipts, Git and GraphQL reads, and unchanged outside scope. Deliver a command and effect matrix, tests, recovery proof and exact route qualification. Require fresh production authorization later.

## 30 · Activate the installation
- [ ] Reproduce the false positive. A fixture, a closed issue and a configured guard list cannot satisfy installed runtime acceptance. Require all 14 guard results, authoritative receipts and fresh independent reads. Prove that an incomplete close is blocked before irreversible effects and that interrupted first delivery recovers by observation without duplicate sends. Qualify one delivered cycle per native leaf and parent. Keep delivered reopen, reversal, restoration of blockers on reopen and a second cycle disabled until independently qualified. Preserve the original delivery history. A disputed close holds affected work.
- [ ] Qualify installed epic and leaf delivery on approved disposable resources. An already approved manual merge may supply delivery evidence after independent verification of the exact PR, base, head, review, CI and landed content. Keep automated PR mutations disabled. #1176 owns their separate qualification. Freeze only after independent review, verified restore, fully classified migration inventory and specific live authorization. Enforce writer suppression, immutable inputs and expected-tip publication. Where GitHub offers no conditional update, allow one authorized writer in a bounded window to project verified native facts to explicitly enumerated pilot targets. Require separate explicit approval before applying this exception to any real target. Record the exact operation, actor, prior value, intended value and readback. Recheck immediately before sending, stop other known writers, verify independently after each effect and audit again after publication. On drift, unknown outcome or missing receipt, hold the affected operation and reconcile by observation. Never retry blindly or accept a matching display alone as delivery proof.
- [ ] Verify real repository identity, Project 24, installed launcher, policy, history, native readbacks and recovery. Sign the evidence and reject stale baselines. Refresh #1260 plan and JIT before Dev. Split operational windows into separately approved work as needed.
# #1457 · Installed admission result · HOLD

No real operation or authority. Generic admission only. The complete authorized rehearsal has not passed. Leave this child open. No migration, activation or candidate issue is authorized. No new dependency. Target selection alone cannot change the findings.

## Evidence

25 December 2026. Remote trunk de361838e013d515e5b03465ed770abb936ccf3c, planning bede83398ce3cdd17012a89f95f593cbda16b465. Installed #1402 M1 CPython 3.13.9. The probe compared all 291 Core and 24 GitHub wheel module files against installed modules and checkout. Reproduce on macOS with the M1 build, the attached admission.py and check shell driver, pointing T at that clean trunk and D at the probe directory. The driver reads Git refs before starting the network-denied isolated interpreter. No credential access. This tests actual installed admission classes with synthetic pins and a counting test double. It is not an end-to-end CLI execution.

| Effect | Required result on a copy | Evidence and disposition |
|---|---|---|
| Parent draft issuance | Stable real identity allowed only under exact grant | host.py Scope accepts the disposable name control but rejects kburson/aitm at construction. pilot_draft.py imports that same Scope. Zero sends. |
| Plan-entry child | Separate binding, parent Dev first | issuance.py PlanEntryIssuer uses the same host contract. Public pilot supplies draft only. Source inspection, no child issued. |
| Membership, parent link, fields | Exact signed writes and independent GraphQL reads | No mounted production writer in this run. Existing read and status repair evidence cannot authorize this combination. No writes attempted. |
| Git publication and transitions | Current authoritative receipts | Existing Git migration on copies and offline lifecycle precedents are separate. No proposed subject or current authorization to qualify these effects. |
| Terminal closeout | Default refusal plus narrowly granted positive control | adoption.py project_ports installs Terminal. With active and authorized checks true, prepare_send held before host preparation for real repository alone, real Project alone and both together. Disposable control reached mock preparation once. No call to its send function. |
| Restart and verification | Lost replies reconciled with no resend, signed readback and no outside changes | No positive real-coordinate simulation reached dispatch. No recovery or positive credit. |

The host policy is provider-specific. Custom injection at the Core boundary is technically possible. It does not supply a supported signed writer by itself. A mounted session still passes through project_ports for signoff. Existing confirmed terminal reads do not support a first send. live_housekeeping.py requests manual repair. A direct GitHub mutation would bypass installed delivery. The qualification pilot and public disposable alternatives also violate this scope. The probe gives no evidence that every possible coordinator is impossible.

## Estimate and decision

Engineering judgment in active hours for a new route using the existing ports, including tests. Draft and plan-entry qualification 1–2. Membership, parent links and fields 1–2. Git publication and transition binding 0.5–1. Conditional terminal dispatch 1–2. Recovery, signed verification, tests and review 1–2. Total 4.5–9 before any feature work. These are estimates, not measurements or a request for that budget. A narrow change to Scope alone still leaves Terminal blocked. A terminal exception alone leaves the existing issuers blocked. No supported prebuilt coordinator was identified in the selected installation. The combined change does not fit the approved four-hour ceiling on this evidence. Stop before code changes and return to the owner under section 20. Reassess if a supported coordinator is supplied or identified. No budget increase inferred.

The available direct backlog includes existing IDs and downstream work. Neither an existing issue nor the #1455 tracking graph demonstrates fresh issuance. The separate advisory comparison is outside this generic result. No subject-specific eligibility, rehearsal or live authority follows from it.
7a70805eb7c8df64363a1260b22f892c714354ee52abd34bc96872ad80bfa1bb  admission.log
f876baee4d102f7eef5760382dedd5b2f7782c5c8da8e7bec7e90e02db5d350e  admission.py
0f84c9416839a6b4ec2ac268a6dba16480c0d7aaeb051ba094e95a39fd796404  check
# #1457 · Use the customer's GitHub configuration

Replan under [product #1](../../../000/1/design/product-requirements.md) for [#1455 outcome 20](../../1455/plan/delivery.md). Scope is one installed parent and leaf path. Preserve the earlier [admission finding](../plan/results.md). Document acceptance confers no authority to implement past the cap, change acceptance criteria, activate, or spend on new work.

## Decision

Use the existing installed Core issuer and housekeeping interfaces. Supply a single per-invocation GitHub adapter selected from the user's project configuration. Keep provider-specific decisions outside Core. Ship built-in tools without a selected customer. No active sample targets, account defaults, repository name patterns or privileged exceptions. The same installed build must work for unrelated repositories and for AITM itself. Honor existing guards, actions, state machine and enforcement. No new service, credential vault, workflow engine or extension framework.

The selected project supplies its repository and remote, branches, expected repository identity, Project owner and identity, field and option mapping, and operation-to-account choices. Resolve only the configured primary or separately selected bot from the user's runtime credential source. Authenticate the actual actor and verify provider access and target identity. No silent substitution, cross-project reuse or secrets in Git, logs or evidence. No hosted operations without configuration. Local Git workflows stay independent.

Use the same destination check on creation, parent link, membership, field changes and completion. Resolve mappings by configured ID and type, including option identities, for fields actually required by the selected workflow. Keep mandatory evidence in native records. Never skip a required field, assume a particular visibility, create missing fields or impose the pilot metrics schema. Missing or ambiguous required mappings hold before effects. Keep disposable names and test-only policies in fixtures. Remove production identity branches from the selected route. Unrelated historical readers or demo tooling confer no authority and are outside this delivery.

## One complete path

Reuse Core's draft and plan-entry claims, Git publication, parent link reconciliation and observation contracts. Bind an installed writer and independent authenticated signing reader. Verify the signed intent digest, subject or stable issuance key, expected prior state, policy, actor, destination, operation and expiry at send. These are project delivery controls, separate from credential access. Keep unconfigured writes disabled. Retain issued identities and durable claims through restart. An uncertain operation is observation-only. Require attributable receipts, independent current Git, issue and GraphQL reads and zero pending effects. Already-correct state requires no new mutation and cannot substitute for missing proof.

Use GraphQL for Project management. Preserve conditional writes where required. A read followed by an unconditional mutation cannot provide atomic comparison. Only explicitly authorized reconstructible projections may use the #1402 bounded single-writer exception, with other writers stopped, last-moment recheck, independent verification after each change and after publication. This exception requires separate live approval. Hold any unsupported operation, including issue closure if its required guarantees cannot be met. Never expand that exception to issuance or closure.

## Acceptance boundary

Under network denial exercise the installed route with only external transport and observations simulated. Use fresh synthetic identities and two configurations, including the real coordinates as test data. Require a genuine owner-selected eligible intake for the full subject rehearsal. Issue the parent through the draft path, reach verified Dev, issue its single leaf, verify the link and membership, publish and verify transitions, then close leaf and parent with current descendant evidence. Missing proof must stop before irreversible effects. Check refusal, dropped replies, restart, no duplicate or unrelated effect and signed reconciliation throughout. Preserve the fourteen ordered checks per subject and separate terminal validation. Actual live proof belongs to #1458–1460.

No GitLab implementation, third-party SDK work, all-provider cleanup, new pilot platform, PR automation or repeat-cycle support. Do not claim distribution-wide compliance from this path. Stop on infeasibility or four cumulative active hours for this child, whichever comes first. Replan before broadening any boundary.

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

    def _repository_visibility(self, row):
        check(row["private"] is True, "repository-public")

    def _project_visibility(self, project):
        return project["public"] is False

    def repository(self):
        row = self._call("GET", "repos/" + self.scope.repository)
        check(row["id"] == self.scope.repository_id, "repository-id")
        check(row["full_name"] == self.scope.repository, "repository-name")
        self._repository_visibility(row)
        check(row["archived"] is False, "repository-archived")
        return row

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
            and self._project_visibility(project)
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



    def basis(request):
        if not active():
            raise Hold("expired housekeeping authority")
        result = source.hosted_basis(request)
        scope = result.scope
        if (
            scope != host.scope
            or request.operation != host.operation
            or host.authorized(scope, request.operation) is not True
        ):
            raise Hold("unbound operator")
        if scope.project == PROJECT:
            if scope.repo != "kburson/aitm" or scope.story in range(1243, 1250):
                raise Hold("bootstrap or foreign repository")
            if "options" in result.accepted:
                rows = list_project_fields(host.get, "kburson", 24)
                approved = options(
                    scope.installation, rows, host.mapping, host.authenticate_mapping
                )
                if not identical(result.accepted["options"], approved):
                    raise Hold("unapproved mapping")
        elif host.isolated_pilot(scope) is not True:
            raise Hold("unknown project")
        return result

    return replace(
        base,
        housekeeping_basis=basis,
        housekeeping=Terminal(host.scope, host.operation, host, active),
    )

    def require_pilot(self, scope):
        if (
            scope.repo == "kburson/aitm"
            or scope.project == PROJECT
            or self.host.isolated_pilot(scope) is not True
        ):
            raise Hold("live cutover disabled")

    def pre_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        return self.host.pre_send(scope, delta)

    def prepare_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        send = self.host.prepare_send(scope, delta)
        if not callable(send):
            raise Hold("unsupported conditional operation")

        def guarded(key):
            self.require(scope, self.operation)
            self.require_pilot(scope)
            return send(key)
        confirmed = self.host.confirmed(scope, operation)
        if type(confirmed) is not bool:
            raise Hold("unknown closure receipt")
        if not confirmed:
            self.require_pilot(scope)
            self.require(scope, operation)
            pending = self.host.pending(scope, operation)
            if type(pending) is not bool:
                raise Hold("unknown pending receipt")
            if pending:
                if self.host.probe(scope, operation) is not True:
                    raise Hold("pending closure requires scoped repair and readback")
            elif any(before):
                raise Hold("unexpected early closure. Reconcile before signoff")
            else:
                try:
                    self.host.advance(scope, operation)
                except TimeoutError:
                    if self.host.probe(scope, operation) is not True:
                        raise Hold("ambiguous closure") from None
        if self.host.confirmed(scope, operation) is not True or not all(state()):
            raise Hold("unconfirmed closure or status")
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
GraphQL Project 24 fields 2026-12-25 during replan: Title, Assignees, Status, Labels, Linked pull requests, Milestone, Repository, Reviewers, Parent issue, Sub-issues progress, Created, Updated, Closed, Priority, Size, Rank, Estimate, Actual, Start date, Cost, Actual coverage, Blocked-By, Disposition.
