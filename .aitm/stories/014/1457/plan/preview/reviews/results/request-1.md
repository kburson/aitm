Formal direct XPR #1457 results round 1. Grok 4.7 High independent reviewer. Codex author and responder. No tools, no delegation. Decide ACCEPT or REVISE naming exact SHA256 a616e2b4b5f010f8c95759601e15f61a7e5b121e2dcd9ed01db7b86c88925549. List actionable findings with IDs or none. Under 300 words.
Review the exact partial results and failure evidence only. Owner selected the Blocked-By preview rehearsal offline under ten agent hours, no live authority or feature work. Verify the causal claim and evidence limitations independently. Assess the narrowest correction and whether the order can already be satisfied. Do not give delivery credit or require completion for an accurate hold report.
TARGET START
# #1457 · Blocked-By preview on disconnected copies

**Partial rehearsal only. Keep #1457 open in Dev.** The owner chose one useful preview as the subject. The simulated parent asks to inspect the blockers that would change for a single issue. Its only required plan entry would add opt-in details to check mode with no writes or change to default behavior. The 3.5 h estimate belongs to this simulated entry. No feature implementation, new backlog items, hosted operations, activation or live authority.

## Inputs and limits

26 December 2026 UTC. Trunk c3288a95b1e71486e81db00209133bdb75594a8c, planning 1bfde832b47894f639cf6c66e4a6633bc6df4131. [Pinned eligibility scan](evidence/eligibility.log) found no overlap for synthetic 900001 and proposed 900002. Neither depends on the gated wave. No hosted graph refresh or eligibility credit. The owner's no-live instruction limits this to a disconnected test.

Rebuilt [both wheels](evidence/wheels.txt), 727 provider tests passed. Used the installed Python entry points under network denial and file-only Git with the pinned workflow, synthetic store and test command, previously captured field definitions and fresh test signing identities. The fixture uses test bootstrap, a simulated provider and an external driver. It does not demonstrate production coordination. [Reproduction and exclusions](evidence/README.md).

## Expected and observed

* [One parent, one membership, one initial Status](evidence/issuance.log). Lost replies after persistence, checked exit 75 and recovered on fresh processes. The initial publication f613b188995c963ffc406d80ee731a3c8478cdfa stayed fixed across acknowledgement, repeat and expiry tests. Pending cleared twice and returned with an expired grant. Three effects throughout those reads.
* [Design](docs/design.md) and [plan](docs/plan.md) had separate direct Grok 4.7 High XPR sessions, two rounds and one respectively. A newline comparison stopped the driver before description. The first design import rejected missing submission times. Used recorded response-file times, revalidated bundles and resumed the same store without changing targets. [Import error](evidence/import-refusal.log).
* [Parent progression](evidence/parent.log). Design had no dedicated Status option. Left Backlog until Refine. Recovered each transition to Refine, Ready for Planning and Planning after process death, with fresh signed reads and six total effects. Status labels are simulated. The reader queries persisted SQLite and Git in a separate process. This tests recovery under one writer, not concurrent writers.

## Stop at Plan → Dev

The installed CLI refused promotion. It reported a completed prerequisite, no selected authored changes and a requirement for the exact accepted aggregate child scope. The remote records tip stayed 686db0f8bd6bda91572992bc53e7dd0f06e52740 with zero children. The published plan bytes match SHA256 6193823abfada64a2b082588318db20d8c1311af7d3dc53c05a1df9441505027. Core's canonical plan digest is a different value, shown in the log.

[First check](evidence/probe1.log) and [fresh replay](evidence/probe2.log) independently reread the same persisted state with identical output. The probe called the installed pickup guard against the published lifecycle and accepted document blobs. It returned accepted-child-scope-empty. Core could prepare the single plan entry first. The configured issuer required a signed dev-parent observation for that entry. The active route read false from the simulated reader against Plan and Planning. The issuer's allows check raised Hold. No child reservation or send was attempted. Before and after each check the same Git tip, six claims, [six effects](evidence/ledger.log), one issue and Planning field remained. This is admission evidence only. The negative reader test does not qualify a future positive binding.

[The approved sequence](../configured.md) requires verified parent Dev before any leaf effect, including issuance. The configured route therefore cannot produce this fresh pair in that order. Do not bypass either check. No child delivery, complete lifecycle, fourteen checks per subject, terminal validation or activation credit. No product changes.

**Proposed decision only.** Allow the approved plan entry to be issued and linked while its parent is in verified Planning, strictly bound to that parent and current accepted plan. Keep child work behind independently verified parent Dev. Preserve aggregate checks. This needs an explicit ordering revision to #1455 and #1457 and exact reviews of the narrow implementation before use. Feasibility beyond this stop remains unproven.

Elapsed through 04:23 UTC from 04:10:23 plus the prior approximately 54 minutes is about 67 minutes including waits, excluding the idle gap. Ten active agent-hours maximum. Review and publication follow this measurement. No exact author token or active-time measurement.
TARGET END
User-approved #1457 plan, step five
5. **Qualify and review, 1–2 h.** Require owner-designated useful non-bootstrap intake before subject rehearsal. Recheck both subjects against the live graph, independent of #1402, #1455 and their gated wave, all dependencies satisfied, exactly one unfinished required leaf and any other descendants complete with current evidence. Use isolated copies, network denied, fresh synthetic authority, external transport fakes only. Exercise configured parent issuance and verified Dev before any leaf effect, child issuance and link, membership, fields, Git publication, transitions, leaf delivery and parent aggregation. Verify fourteen ordered checks plus terminal validation for each. Drop replies at each mutation boundary and restart. Require an independent authenticated reader to observe the same persisted provider state and sign the readback. A writer echo or stubbed answer fails. Require one logical effect, no uncertain resend, ambiguous holds, independent signed Git and GraphQL readback, no outside writes and no pending effects on success. Retain inputs, hashes, actual effects, timing, independent replay, limitations and exact result XPR under #1457. For any code PR require candidate tests, authenticated CI and verifier, SAR and independent passing Grok 4.7 High XPR on the exact head before manual merge. Recheck landing and replay affected checks on the installed build. Renew review of changed targets.
Prior accepted parent plan excerpt
3–4 h of delivery overhead only. Log feature effort separately against its independently approved estimate and cap. It never counts toward the four-hour overhead stop or triggers that stop by itself. Do not start feature work without a bounded budget. Requires 30. Obtain separate live subject authorization for parent and child, exact effects, PR and time window. Use installed issuance and workflow. Require installed parent issuance and verified parent Dev before any leaf effect including issuance. For the leaf carry out planning, review, implementation, tests, manual PR, exact gates and landing. Run the configured fourteen checks by identifier in phase order, with separate mandatory terminal validation. Reject incomplete evidence on copies. Require authoritative publication receipts, current independent signed Git, issue and Project GraphQL observations matching planning, no pending effects and one delivered result. Reconcile lost responses without blind retry. Retain native records, linked PR, cost and independent acceptance.
Installed sources at c3288a95b1e71486e81db00209133bdb75594a8c
def pin_aggregate_scope(call: GuardCall) -> PinnedScope | GuardDecision:
    """Reuse the C29 pickup proof for evaluation of required completion."""
    epic = call.story
    design = epic.accepted_documents.get("design")
    if design is None or design.policy_digest != call.policy_digest:
        return GuardDecision("unavailable", "aggregate-design-unavailable")
    _, design_read = pin_accepted_document(
        epic.story_id, design, call.blobs.get(design.path)
    )
    plan = epic.accepted_documents.get("plan")
    if epic.kind != "epic" or plan is None or plan.policy_digest != call.policy_digest:
        raise DecompositionUnavailable(
            "Current accepted aggregate plan is unavailable."
        )
    header, plan_read = pin_accepted_document(
        epic.story_id, plan, call.blobs.get(plan.path)
    )
    raw_entries = header.get("decomposition")
    if raw_entries is None:
        return GuardDecision("unavailable", "accepted-decomposition-unavailable")
    entries = DecompositionMap.model_validate_json(dumps(raw_entries)).root
    if not epic.relationships.children:
        return GuardDecision("blocked", "accepted-child-scope-empty")

    children = {}
    reads = [design_read, plan_read]
    for number in epic.relationships.children:
        if number == epic.story_id:
            return GuardDecision("blocked", "aggregate-self-target")
        path = story_event_path(number)
def _aggregate_scope(call: GuardCall) -> GuardDecision:
    from aitm_core.aggregation import pin_aggregate_scope

    pinned = pin_aggregate_scope(call)
    if isinstance(pinned, GuardDecision):
        return pinned
    return GuardDecision("pass", "accepted-child-scope-current", reads=pinned.reads)

def evaluate_kind_guard(
    call: GuardCall,
    *,
    source: SourceSnapshot | None,
    aggregate: AggregateEvidence | None,
) -> GuardDecision:
    """Read domain evidence while leaving uninstalled authorities explicitly unavailable."""
    kind = kind_requirements(call.story.kind, "implementation")
    if call.identifier == "core.plan.admission-ready":
        return GuardDecision("pass", "kind-applicable-to-plan")
    try:
        if call.identifier == "core.plan.pickup-basis-current":
            if kind.evidence == "aggregate":
                return _aggregate_scope(call)
            if call.story.graduation.source_kind == "plan-entry":
                return GuardDecision(
                    "unavailable", "qualified-child-jit-port-unavailable"
    def issuer(self, intent):
        require(
            intent.delivery_target is not None
            and intent.delivery_target.ref == self.route.destination.code_ref
        )
        require(intent.operation_id == self.route.operation)
        factory = DraftIssuer if intent.parent is None else PlanEntryIssuer
        require(intent.kind == ("epic" if intent.parent is None else "story"))

        def active():
            self.route.active()
            if intent.parent is not None:
                require(
                    self.route.read(("dev-parent", intent.parent, intent.source_digest))
                    is True
                )
            return True

        return factory(replace(self, claim=lambda k, r: active()), intent, active)

    def confirm_creation(self, key, payload, ref):
        row = Backlog(self).issue(ref)
        require(row["body"] == payload["body"] and row["user"]["id"] == self.actor_id)
        self.route.receipt(key, "POST", self.root, payload, [ref.number, row["id"]])

    def link(self, action, child, parent):
        require(self.route.read(("dev-parent", parent.number, child.number)) is True)
        host = replace(self, pair=(child, parent))
        result = Backlog(host).edge(action, child, parent, "parent", True)
        if result.status == "completed":
            path, data, _ = host._link_request()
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
---
{"schema":"aitm.doc/v1","role":"design","story":900001,"title":"Review Blocked-By changes for one issue"}
---
An operator checking one issue needs to see exactly which prerequisites a sync would add and remove. Offer an explicit detail flag on the existing single-issue check. Show separate added and removed issue numbers in ascending order, with an explicit empty result in either group. Reuse the existing comparison and stop before any mutation. Preserve ordinary check output, exit behavior and sync behavior. Reject the flag outside a single-issue check before any effect.

One required child covers the output and isolated tests. The parent accepts that child once the tests demonstrate additions, removals, no change, unchanged defaults and no writes. No other descendants or dependencies. No repair, sync logic changes or additional feature. This document is a disconnected rehearsal input only.

The parent additionally requires tests for ascending numbers in each group, an explicit empty marker on either or both sides, unchanged sync and exit behavior for existing invocations, and unsuccessful exit for an out-of-scope detail flag before comparison output, sync or any write.
---
{"schema":"aitm.doc/v1","role":"plan","story":900001,"title":"Review Blocked-By changes for one issue","source":"source:d61f4bd00bafb4b75c738b833a05eeff258df21b:75c9fd9a45e333b88a0362331a1ac185d3e8f9ac","decomposition":{"first":{"kind":"story","description":{"title":"Preview exact blocker additions and removals","scope":"Read-only opt-in details for one issue. No change to default output or writes.","actor":"Operator","want":"see exactly which prerequisites would change","so_that":"I can verify a sync before applying it"},"agent_hours":3.5,"size":"S","priority":"P1","deliverable":"Opt-in single-issue check output and tests","verification":"Focused isolated board sync tests with mutation spies","acceptance_criteria":["Show sorted additions and removals including empty sets","Preserve default output and exit behavior","Reject invalid combinations and perform zero writes"],"dependencies":[]}}}
---
One required entry. Use isolated failing tests with fake issue reads and spies on every planning, board and relationship write. Cover add, remove, mixed, no change, default output and invalid combinations. In tools/board_sync/local_sync.py accept --details only with --check and one issue. Render that issue's computed adding and removing sets as sorted prerequisite numbers, including an explicit empty group. Return at the existing check boundary. Do not change comparison, repair, sync, or normal output. Run the focused board sync tests and retain zero-write and default-output evidence. Complete the parent only after this child passes and its delivery is verified. No other feature work. Rehearsal only, no authority to implement the feature.

Assert ascending prerequisite numbers, explicit empty markers on either or both sides, byte-for-byte default output, unchanged sync and existing exit behavior. Invalid --details use must exit unsuccessfully before any comparison output, sync or write. Require all of these checks for acceptance.
design declared-manual sha256:7e856f9313e656b55c93884b6a06e018b6466551c3dbe4fe8926c23509156220
plan declared-manual sha256:6193823abfada64a2b082588318db20d8c1311af7d3dc53c05a1df9441505027
== evidence/eligibility.log ==
planning 1bfde832b47894f639cf6c66e4a6633bc6df4131 board sha256 5ebb143bd54c8728e6d493ae77886394a87bc0a40fb16d039f0599322f064b8c records 836 relations 4226 pair overlap 0
New simulated epic 900001. One required entry first, story 900002 reserved in simulator only. No dependencies, other descendants, or historical links. Parent closure requires this one leaf.
== evidence/import-refusal.log ==
('review', 'import') integrity-error not-applicable 236d1b6786e8312113876a7d85bb5b35aa9f6319
AssertionError: {'schema': 'aitm.command-result/v1', 'operation_id': '912a9488cb41484e872dfa6cacc79f36', 'local': 'integrity-error', 'publication': 'not-applicable', 'pending': [], 'evidence': ['submitted review evidence requires participant and submission time'], 'recovery': None}
== evidence/init.log ==
init completed verified
reference policy f076517528b7ac42beef7d8a71470e81b534e9b255bcafb6d0c23dde323d3121 synthetic a47f149c68ab8f415c6ca37ff433f2ea4c6d5e3775006530096136bbf5f5fe93 6005276ce35c017b20ff629995b845a27d0a622c100689d2530f5629eaf5a803 37027076-212f-4fb6-9026-138dfc513735
namespace github:kburson/aitm
backlog='github' backlog_repository='kburson/aitm' numbering_namespace='github:kburson/aitm' 1b87ab63f50648bb81c4c048ecddbbb5
== evidence/issuance.log ==
== create ==
== recover ==
{"schema":"aitm.command-result/v1","operation_id":"c93ba9cb83c942a19931909b3e33529f","local":"completed","publication":"verified","pending":["project-backlog:c93ba9cb83c942a19931909b3e33529f"],"evidence":["Code policy freshness: fresh.","Committed policy d61f4bd00bafb4b75c738b833a05eeff258df21b (configuration 6005276ce35c017b20ff629995b845a27d0a622c100689d2530f5629eaf5a803).","Shared planning status: verified."],"recovery":null,"issue":900001}

recover confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 1
== capture ==
{"schema":"aitm.command-result/v1","operation_id":"c93ba9cb83c942a19931909b3e33529f","local":"completed","publication":"verified","pending":["project-backlog:c93ba9cb83c942a19931909b3e33529f"],"evidence":["Verified the retained graduation."],"recovery":null,"issue":900001}

capture confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 1
== member ==
persisted then process death member offline-item-900001
== member-again ==
member-again confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 2
== set-Backlog ==
persisted then process death set-Backlog ['offline-item-900001', 'f75ad846']
== verify-Backlog ==
verify-Backlog confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 3
== seal ==
seal confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 3
== ack ==
{"schema":"aitm.command-result/v1","operation_id":"c93ba9cb83c942a19931909b3e33529f","local":"completed","publication":"verified","pending":[],"evidence":["Verified the retained graduation."],"recovery":null,"issue":900001}

ack confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 3
== repeat ==
{"schema":"aitm.command-result/v1","operation_id":"c93ba9cb83c942a19931909b3e33529f","local":"completed","publication":"verified","pending":[],"evidence":["Verified the retained graduation."],"recovery":null,"issue":900001}

repeat confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 3
== stale ==
{"schema":"aitm.command-result/v1","operation_id":"c93ba9cb83c942a19931909b3e33529f","local":"completed","publication":"verified","pending":["project-backlog:c93ba9cb83c942a19931909b3e33529f"],"evidence":["Verified the retained graduation."],"recovery":null,"issue":900001}

stale confirmed f613b188995c963ffc406d80ee731a3c8478cdfa 3
== evidence/ledger.log ==
1,approved,e133aa90a5424939a7d8ff8da45469844bd337cd1179dd7f69f30aee6988fe68,802,58269217f394def00964fa6e6eefeaea1724e72cd04405cc27ad2f563752b3d5,"[900001, 900101]"
2,c93ba9cb83c942a19931909b3e33529f,d5a75110626bb3e8539285fdfe4f2e2ce683a8bffef89fa3913359f028e2e4a1,802,cf49e09190b085f5512111364656da0741d269d8b10cf610ff339b8f1ecf1b20,"""offline-item-900001"""
3,c93ba9cb83c942a19931909b3e33529f,6bb373afdc353ef5e0e68fd1dffb215adcb536b58c894d48f787afadcfd69f80,802,65a46b54fda6af2e6e6193b361e6a62191cd3365c7825acc799e7985d19e6b77,"[""offline-item-900001"", ""f75ad846""]"
4,stage-dd38d23844742c6fc29ffd9676def50941757916,113277b9c3a4a5ccc0a6a7bf70e83fd7fcecc1e1fa1d8b36e90ec87e3ad9dace,802,cf14de78907ec2b3966dc3e1a0298ada113a12f91ae42b1e06467f527b94bdad,"[""offline-item-900001"", ""d220c89a""]"
5,stage-ef353099aebdf1266971b0922e907d97e1e80c0e,db4c0061589011b4a4f93be8a3107b137115cd2d3aded679ee4151320a731331,802,22325c24c0f27eb463a93edffccb2c5961e0dd3461564fd4dbbbd4f8d2898ffa,"[""offline-item-900001"", ""08afe404""]"
6,stage-d7b7ae25781b8dab0d065ee0e68ae68793e79338,f95b22b7357640b3b4558a17c19d56cfe02120b5a9261994d8ce7c803f82c3b1,802,5d4015fb6606eb3a651ad72074ed6dbd1da3825b440396f14b0e4c5f87b7d3ed,"[""offline-item-900001"", ""658d1445""]"
== evidence/parent.log ==
('describe', 900001) completed verified 15f1adc06010ed8c61940fe3420494b3c87217ae
('bind', 900001) completed not-applicable 15f1adc06010ed8c61940fe3420494b3c87217ae
('promote', 900001) completed verified 512268ddc2873479bc8e734afd8a165bb3191a41
('sync', 900001) completed verified 236d1b6786e8312113876a7d85bb5b35aa9f6319
('review', 'import') completed verified 840dc1f1d07a07545013cb97d382c29072a8be4d
('design', 'accept') completed verified 4d650c30c8bc4f66cc787a816f1f973fbb11e771
('promote', 900001) completed verified dd38d23844742c6fc29ffd9676def50941757916
persisted then process death set-refine ['offline-item-900001', 'd220c89a']
observed refine dd38d23844742c6fc29ffd9676def50941757916 d220c89a 4
('estimate', '--story') completed verified 8881ac3535492efc4fd1b08f4d4796bca24a4294
('promote', 900001) completed verified ef353099aebdf1266971b0922e907d97e1e80c0e
persisted then process death set-ready-for-plan ['offline-item-900001', '08afe404']
observed ready-for-plan ef353099aebdf1266971b0922e907d97e1e80c0e 08afe404 5
('promote', 900001) completed verified d7b7ae25781b8dab0d065ee0e68ae68793e79338
persisted then process death set-plan ['offline-item-900001', '658d1445']
observed plan d7b7ae25781b8dab0d065ee0e68ae68793e79338 658d1445 6
('sync', 900001) completed verified 2771eed7496d277f813acea74b7712e0805605d2
('review', 'import') completed verified 99dae214a91d77533f13c6755a6b953024a439fb
('plan', 'accept') completed verified 686db0f8bd6bda91572992bc53e7dd0f06e52740
parent before Dev plan [] 455fd4a1369b15588fa1923b36bd808eb48eddb40a7c2f0f6bc09d44fb0517ce
('promote', 900001) refused not-applicable 686db0f8bd6bda91572992bc53e7dd0f06e52740
Dev decision {"schema": "aitm.command-result/v1", "operation_id": "ad27da3b20724d20aa052d981718f9c7", "local": "refused", "publication": "not-applicable", "pending": [], "evidence": ["Completed transition prerequisite operation 0069cbf4350c498d962b75f80afea5a2.", "No selected authored changes.", "The exact accepted aggregate child scope is required."], "recovery": null}
after plan [] 686db0f8bd6bda91572992bc53e7dd0f06e52740 686db0f8bd6bda91572992bc53e7dd0f06e52740
== evidence/probe1.log ==
before ['686db0f8bd6bda91572992bc53e7dd0f06e52740', 6, 6, 1, [('{"field": {"id": "PVTSSF_lAHOABCEY84Bq1hZzhpK0ds"}, "updatedAt": "2026-12-26T04:21:02.248853+00:00", "name": "Planning", "optionId": "658d1445"}',)]] plan 455fd4a1369b15588fa1923b36bd808eb48eddb40a7c2f0f6bc09d44fb0517ce guard GuardDecision(status='blocked', code='accepted-child-scope-empty', reason=None, reads=(), plan_generation=None, source=None, binding=None, source_commits=None, candidate_admission=None, local_candidate_admission=None, local_delivery_phase=None, deliverable=None, composed_source=None)
active route, signed dev-parent false
plan entry issuance admission held
after ['686db0f8bd6bda91572992bc53e7dd0f06e52740', 6, 6, 1, [('{"field": {"id": "PVTSSF_lAHOABCEY84Bq1hZzhpK0ds"}, "updatedAt": "2026-12-26T04:21:02.248853+00:00", "name": "Planning", "optionId": "658d1445"}',)]]
== evidence/probe2.log ==
before ['686db0f8bd6bda91572992bc53e7dd0f06e52740', 6, 6, 1, [('{"field": {"id": "PVTSSF_lAHOABCEY84Bq1hZzhpK0ds"}, "updatedAt": "2026-12-26T04:21:02.248853+00:00", "name": "Planning", "optionId": "658d1445"}',)]] plan 455fd4a1369b15588fa1923b36bd808eb48eddb40a7c2f0f6bc09d44fb0517ce guard GuardDecision(status='blocked', code='accepted-child-scope-empty', reason=None, reads=(), plan_generation=None, source=None, binding=None, source_commits=None, candidate_admission=None, local_candidate_admission=None, local_delivery_phase=None, deliverable=None, composed_source=None)
active route, signed dev-parent false
plan entry issuance admission held
after ['686db0f8bd6bda91572992bc53e7dd0f06e52740', 6, 6, 1, [('{"field": {"id": "PVTSSF_lAHOABCEY84Bq1hZzhpK0ds"}, "updatedAt": "2026-12-26T04:21:02.248853+00:00", "name": "Planning", "optionId": "658d1445"}',)]]
== evidence/start.log ==
('describe', 900001) completed verified 15f1adc06010ed8c61940fe3420494b3c87217ae
('bind', 900001) completed not-applicable 15f1adc06010ed8c61940fe3420494b3c87217ae
('promote', 900001) completed verified 512268ddc2873479bc8e734afd8a165bb3191a41
('sync', 900001) completed verified 236d1b6786e8312113876a7d85bb5b35aa9f6319
== evidence/wheels.txt ==
7bf5343921cee698464e58c364272ff8b764f3801251d927b66c3f2f5142cfb5  aitm_core-0.1.0-py3-none-any.whl
9a1b7f6f149e035b648ebf71996ae1e5c9bd7703ac5568462c485fffb70eef81  aitm_github-0.2.0-py3-none-any.whl
== evidence/tests ==
........................................................................ [  9%]
........................................................................ [ 19%]
........................................................................ [ 29%]
........................................................................ [ 39%]
........................................................................ [ 49%]
........................................................................ [ 59%]
........................................................................ [ 69%]
........................................................................ [ 79%]
........................................................................ [ 89%]
........................................................................ [ 99%]
.......                                                                  [100%]
727 passed in 4.26s
== evidence/harness/parent.py ==
"""Only use installed entry points on the network-denied copy."""
import sys,os,subprocess,json,hashlib
from pathlib import Path
from aitm_core.cli.app import build_cli
from aitm_core.models.binding import Binding,StoryRef
from aitm_core.setup.init import _active_installation
from aitm_core.services import preflight_policy
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path
from aitm_core.setup.journal import state_directory
from typer.testing import CliRunner
tmp=Path(sys.argv[1])
os.chdir(tmp/'root')
anchor,_=_active_installation(Repository(Path.cwd(),'refs/heads/records'))
repo=anchor.repository
policy=preflight_policy(anchor).policy
n=900001
def remote():
 return subprocess.check_output(["git","-C",tmp/"fixture-planning","rev-parse","records"],text=True).strip()
def life():
 path=story_event_path(n)
 return fold(repo.read_blobs(repo.tip().tree,(path,))[path].splitlines(keepends=True),core_reducers()).domains['lifecycle']
def current():return life().workflow_state.state_id
def call(*args):
 prior=remote()
 out=CliRunner().invoke(build_cli(),['--json',*map(str,args)])
 if not out.stdout:raise AssertionError(out.output) from out.exception
 r=json.loads(out.stdout);r=r.get('result',r)
 print(args[:2],r['local'],r.get('publication'),remote(),flush=True)
 if args[-1]=='dev':
  print('Dev decision',json.dumps(r),flush=True)
  print('after',current(),list(life().relationships.children),prior,remote())
  assert remote()==prior and current()=='plan' and not life().relationships.children
  assert r['local']!='completed'
  return r
 assert r['local']=='completed',r
 if args[0]=='promote' and args[-1] in ('refine','ready-for-plan','plan'):
  assert remote()==repo.tip().revision
  for prefix,rc in [('set-',75),('verify-',0)]:
   code=subprocess.run([sys.executable,'-IB',Path(__file__).with_name('stage.py'),tmp,prefix+args[-1]],cwd=tmp.parent).returncode
   assert code==rc,(code,rc)
 return r
paths={role:f'.aitm/stories/9000/{n}/{role}/current.md' for role in ('design','plan')}
if current()=='backlog' and not life().description:
 assert (tmp/'backlog-verified').read_text().strip()==remote()
 (tmp/'anchor').write_text(anchor.store.model_dump_json())
 (tmp/'scope.md').write_text('Opt-in single-issue Blocked-By preview with sorted additions and removals. Preserve default output. Zero writes.\n')
 call('describe',n,'--title','Review Blocked-By changes for one issue','--as','Operator','--want','see exact blockers to add or remove','--so-that','I can check before syncing','--scope-file',tmp/'scope.md','--anchor',tmp/'anchor','--installation',state_directory(repo)/'installation.json')
lease=Workspace(anchor).lookup(StoryRef(story=n))
if lease is None:
 lease=Binding.model_validate_json(call('bind',n,'--session','Codex-1457','--path',paths['design'],'--path',paths['plan'])['evidence'][0])
flags=('--binding',lease.identity,'--generation',lease.generation,'--session',lease.session)
def doc(role):
 path=paths[role]
 if role in life().accepted_documents:return
 raw=(tmp.parent/'docs'/(role+'.md')).read_bytes()
 f=Path(path);f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists():f.write_bytes(raw);call('sync',n,*flags,'--path',path)
 assert f.read_bytes()==raw
 bundle=tmp.parent/'reviews'/role/'portable'
 assert bundle.exists()
 mapping=tmp/(role+'-identities.json')
 people=[dict(namespace='story-900001',session=a,provider=b) for a,b in (('Codex-1457','openai'),(role,'xai'))]
 mapping.write_text(json.dumps(dict(evidence="Distinct direct CLI review sessions recorded with #1457",bindings=[dict(participant=p,session_id=p["session"],provider_family=p["provider"]) for p in people])))
 review=('--story',n,'--doc',path,*flags,'--identity-map',mapping)
 if not (tmp/(role+'-import')).exists():
  call('review','import',bundle,*review,'--expected-base',hashlib.sha256(raw).hexdigest())
  (tmp/(role+'-import')).touch()
 log=story_event_path(n)
 evidence=fold(repo.read_blobs(repo.tip().tree,(log,))[log].splitlines(keepends=True),core_reducers()).domains['evidence']
 ids=list(evidence.document_reviews)
 call(role,'accept',*review,'--review',ids[-1])
if current()=='backlog':call('promote',n,*flags,'--target','design')
if current()=='design':
 doc('design')
 call('promote',n,*flags,'--target','refine')
if current()=='refine':
 if 'refine' not in life().estimates:call('estimate','--story',n,*flags,'--phase','refine','--hours','3.5','--size','S','--priority','P1','--source','offline','--rationale','One preview child in disconnected rehearsal')
 call('promote',n,*flags,'--target','ready-for-plan')
if current()=='ready-for-plan':call('promote',n,*flags,'--target','plan')
assert current()=='plan'
doc('plan')
print('parent before Dev',current(),list(life().relationships.children),life().accepted_documents["plan"].canonical_digest,flush=True)
call("promote",n,*flags,"--target","dev")
== evidence/harness/stage.py ==
"""Admission only. Existing synthetic issue, no real or proposed work selected."""
import json,os,sys,sqlite3,subprocess,importlib
from pathlib import Path
from dataclasses import asdict
from time import time
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import Repository
from aitm_core.services import preflight_policy
from aitm_github.configured import Account,Destination,Field,Route,Permit
from aitm_github.configured_board import Board
from aitm_github.source import digest
from aitm_core.providers.housekeeping import Hold
for name in ("aitm_core","aitm_github.configured_board","aitm_github.configured"):
    assert Path(importlib.import_module(name).__file__).resolve().is_relative_to(Path(sys.prefix))
here=Path(__file__).resolve().parent
sys.path.append(str(here))
from read import sign
os.chdir(sys.argv[1])
phase=sys.argv[2]
db=sqlite3.connect("provider.db")
if phase=="create":
    db.executescript("""
    create table claims(id primary key,fingerprint,operation);
    create table effects(id primary key,actor,request,observed);
    create table issues(number primary key,node,item,state);
    create table facts(item,field,data,primary key(item,field));
    create table payload(number primary key,body);
    """)
def installation():
    return _active_installation(Repository(Path.cwd()/"root","refs/heads/records"))[0]
anchor=installation()
policy=preflight_policy(anchor).policy
assert policy
schema=json.loads((here/"fields.json").read_text())
status={}
fields=[]
for f in schema["fields"]["nodes"]:
    name=f["name"]
    key={"Blocked-By":"blocked","Linked pull requests":"linked-pr"}.get(name,name.lower().replace(" ","-"))
    extra={}
    choices=f.get("options",[])
    if key=="disposition":
        underlying=json.loads((here/"witness.json").read_text())["issueFieldValue"]["field"]
        extra=dict(issue_field=underlying["id"],witness=1449)
        choices=underlying["options"]
    f=Field(key,f["id"],f["dataType"],tuple((x["name"],x["id"]) for x in choices),**extra)
    if key=="status":status=dict(f.options)
    fields.append(f)
d=Destination(anchor.code_repository,1450406435,anchor.issuer.numbering_namespace,anchor.store.store_uuid,anchor.store.planning_remote,anchor.store.code_default_ref,anchor.store.planning_ref,policy.source.digest,policy.workflow.digest,schema["id"],"kburson",24,tuple(fields),Account("primary",801),Account("bot",802),801)
assert d.repository=="kburson/aitm" and d.namespace=="github:"+d.repository
class Operator:
    def current(self):return d
    def installation(self):return anchor
    def active(self,dest,op,a):
        return dest==d and op in allowed_ops and a==d.bot and all(subprocess.check_output(["git","-C",folder/"root","remote","get-url",r],text=True).strip()==str(folder/r) for r in ("fixture-planning","fixture-remote"))
    def observe(self,dest,op,r,nonce):
        return json.loads(subprocess.check_output([sys.executable,"-IB",here/"read.py"],cwd=folder,input=json.dumps([asdict(dest),op,r,nonce]).encode()))
    def verify(self,role,pin,sig):
        (folder/"current.sig").write_text(sig+"\n")
        return subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f",folder/"allowed","-I",role,"-s",folder/"current.sig"],input=pin.encode()).returncode==0
    def permit(self,e):
        assert e.actor==d.bot and e.destination==d and e.operation==operation
        expiry=int(time())+300
        self.effect=e
        return Permit(e.fingerprint,expiry,sign(str(folder/"permit"),digest(["permit",e.fingerprint,expiry])))
    def exclusive(self,e):
        return e==self.effect and e.key==route.claim_key(["status",node,item,operation])
    def lookup(self,k):
        row=db.execute("select fingerprint from claims where id=?",(k,)).fetchone()
        return row[0] if row else None
    def consume(self,k,pin):
        with db:return db.execute("insert or ignore into claims values(?,?,?)",(k,pin,operation)).rowcount==1
    def exchange(self,a,m,p,b):
        assert a==d.bot
        if m=="GET":
            assert p=="repos/"+d.repository
            return dict(id=d.repository_id,full_name=d.repository,permissions=dict(push=True),archived=False)
        if p=="graphql" and b["query"].startswith("query"):
            assert b["variables"]["project"]==d.project
            return dict(data=dict(viewer=dict(databaseId=a.actor),node=dict(id=d.project,owner=dict(login=d.owner),number=24,closed=False,viewerCanUpdate=True,fields=dict(nodes=schema["fields"]["nodes"],pageInfo=dict(hasNextPage=False)))))
        e=self.effect
        assert self.lookup(e.key)==e.fingerprint and digest([m,p,b])==e.request
        assert m=="POST"
        with db:
            if p=="repos/"+d.repository+"/issues":
                assert phase=="create" and b["body"].startswith("<!-- aitm.draft/v1 ")
                db.execute("insert into issues values(?,?,NULL,'OPEN')",(number,node))
                db.execute("insert into payload values(?,?)",(number,json.dumps(b)))
                result=[number,number+100]
            else:
                assert p=="graphql"
                v=b["variables"]
                assert v["project"]==d.project
                if "content" in v:
                    assert phase=="member" and v["content"]==node
                    assert db.execute("update issues set item=? where node=? and item is NULL",(item,node)).rowcount==1
                    result=item
                else:
                    assert phase.startswith("set-") and v["item"]==item and v["field"]==d.binding("status").id and v["value"]=={"singleSelectOptionId":desired}
                    row=dict(field=dict(id=v["field"]),updatedAt=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),name=label,optionId=desired)
                    db.execute("insert or replace into facts values(?,?,?)",(item,v["field"],json.dumps(row)))
                    result=[item,desired]
            db.execute("insert into effects values(?,?,?,?)",(e.key,a.actor,e.request,json.dumps(result)))
        print("persisted then process death",phase,result,flush=True)
        os._exit(75)

folder=Path.cwd()
number=900001
node="offline-issue-"+str(number)
item="offline-item-"+str(number)
def git(*args):
    return subprocess.check_output(["git","-C",folder/"fixture-planning",*args],text=True).strip()
def one(suffix):
    path,=[p for p in git("ls-tree","-r","--name-only","records").splitlines() if p.endswith(suffix)]
    return json.loads(git("show","records:"+path))
from aitm_core.providers.backlog import GraduationIntent
from aitm_github.configured_issues import IssueHost
from aitm_core.cli.app import main
from aitm_core.providers.projection_recovery import Binding,Grant,Acknowledgement
from aitm_github.configured_reader import Reader
import io,contextlib

from state import state
tip,current,children=state(folder)
label,prev={"refine":("Refine","Backlog"),"ready-for-plan":("Ready for Planning","Refine"),"plan":("Planning","Ready for Planning")}[current]
assert phase in ("set-"+current,"verify-"+current) and not children
desired=status[label]
operation="stage-"+tip
allowed_ops={operation}
route=Route(d,Operator(),operation,"bot")
board=Board(route,number,node)
assert route.read(("stage",tip,current)) is True
board.transition(item,status[prev],desired)
assert state(folder)==(tip,current,[])
print("observed",current,tip,desired,db.execute("select count(*) from effects").fetchone()[0])
== evidence/harness/read.py ==
"""Independent process reading the durable simulated service and Git refs."""
import json,sys,sqlite3,subprocess
from aitm_github.source import digest
from pathlib import Path
from hashlib import sha256
from dataclasses import asdict

def sign(role,pin):
    return subprocess.check_output(["ssh-keygen","-Y","sign","-q","-n","configured-test","-f",role],input=pin.encode()).decode().strip()

def records():
    return sqlite3.connect("file:provider.db?mode=ro",uri=True)

def page(rows):
    return dict(nodes=rows,totalCount=len(rows),pageInfo=dict(hasNextPage=False))

def answer(d,op,r):
    db=records()
    if r[0] in ("stage","dev-parent"):
        sys.path.append(str(Path(__file__).parent))
        from state import state
        tip,current,children=state(".")
        if r[0]=="stage":return (tip,current,children)==(r[1],r[2],[]) and op=="stage-"+tip
        status=next(x for x in d["fields"] if x["key"]=="status")
        row=db.execute("select data from facts where field=?",(status["id"],)).fetchone()
        return r[1]==900001 and current=="dev" and json.loads(row[0])["optionId"]==dict(status["options"])["Dev"]
    if r[0]=="GET":
        path=r[1]; root="repos/"+d["repository"]+"/issues"
        assert path.startswith(root)
        rows=[dict(number=n,id=n+100,user=dict(id=802),repository_url="https://api.github.com/repos/"+d["repository"],state="open",**json.loads(b)) for n,b in db.execute("select number,body from payload order by number")]
        if path.startswith(root+"?"):return rows
        row,=[v for v in rows if path==root+"/"+str(v["number"])]
        return row
    if r[0]=="publication":
        b=r[1]
        git=lambda *a:subprocess.check_output(["git","-C","fixture-planning",*a],text=True).strip()
        assert b==json.loads(Path("binding").read_text()) and b["operation"]==op
        stream=".aitm/stories/9000/900001/events.jsonl"
        first=json.loads(git("show",b["publication"]+":"+stream).splitlines()[0])
        return git("rev-parse","records")==b["publication"] and first["type"]=="core.story.graduated" and first["operation_id"]==b["transaction"]
    if r[0] in ("issuer","acknowledgement"):
        ack=json.loads(Path("ack").read_text())
        assert subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f","allowed","-I","permit","-s","ack.sig"],input=digest(ack).encode()).returncode==0
        return ack if r[0]=="acknowledgement" and r[1]==ack["grant"] else r[1]==ack
    if r[0]=="receipt":
        _,key,pin,actor,request,result=r
        row=db.execute("select fingerprint,actor,request,observed,operation from claims join effects using(id) where id=?",(key,)).fetchone()
        return row is not None and row==(pin,actor,request,json.dumps(result),op)
    if r[0]=="graphql":
        assert r[1]["query"].startswith("query ConfiguredIssue")
        args=r[1]["variables"]
        assert args["owner"]+"/"+args["repo"]==d["repository"]
        n=args["number"]
        if n==1449:
            issue="witness"
            item="fixture"
            values=[json.loads(Path(__file__).with_name("witness.json").read_text())]
            state="CLOSED"
        else:
            issue,item,state=db.execute("select node,item,state from issues where number=?",(n,)).fetchone()
            values=[json.loads(v) for v, in db.execute("select data from facts where item=?",(item,))]
        items=[] if item is None else [dict(id=item,isArchived=False,project=dict(id=d["project"]),fieldValues=page(values))]
        return dict(data=dict(viewer=dict(databaseId=d["reader"]),repository=dict(databaseId=d["repository_id"],nameWithOwner=d["repository"],issue=dict(id=issue,number=n,state=state,stateReason="COMPLETED" if state=="CLOSED" else None,projectItems=page(items)))))
    raise ValueError(r[0])

if __name__=="__main__":
    d,op,r,nonce=json.load(sys.stdin)
    v=answer(d,op,r)
    pin=digest(["read",digest([d,op,d["reader"],r,nonce]),v])
    print(json.dumps([v,sign("read",pin)]))
== evidence/harness/probe.py ==
"""Admission only. Existing synthetic issue, no real or proposed work selected."""
import json,os,sys,sqlite3,subprocess,importlib
from pathlib import Path
from dataclasses import asdict
from time import time
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import Repository
from aitm_core.services import preflight_policy
from aitm_github.configured import Account,Destination,Field,Route,Permit
from aitm_github.configured_board import Board
from aitm_github.source import digest
from aitm_core.providers.housekeeping import Hold
for name in ("aitm_core","aitm_github.configured_board","aitm_github.configured"):
    assert Path(importlib.import_module(name).__file__).resolve().is_relative_to(Path(sys.prefix))
here=Path(__file__).resolve().parent
sys.path.append(str(here))
from read import sign
os.chdir(sys.argv[1])
phase=sys.argv[2]
db=sqlite3.connect("provider.db")
if phase=="create":
    db.executescript("""
    create table claims(id primary key,fingerprint,operation);
    create table effects(id primary key,actor,request,observed);
    create table issues(number primary key,node,item,state);
    create table facts(item,field,data,primary key(item,field));
    create table payload(number primary key,body);
    """)
def installation():
    return _active_installation(Repository(Path.cwd()/"root","refs/heads/records"))[0]
anchor=installation()
policy=preflight_policy(anchor).policy
assert policy
schema=json.loads((here/"fields.json").read_text())
status={}
fields=[]
for f in schema["fields"]["nodes"]:
    name=f["name"]
    key={"Blocked-By":"blocked","Linked pull requests":"linked-pr"}.get(name,name.lower().replace(" ","-"))
    extra={}
    choices=f.get("options",[])
    if key=="disposition":
        underlying=json.loads((here/"witness.json").read_text())["issueFieldValue"]["field"]
        extra=dict(issue_field=underlying["id"],witness=1449)
        choices=underlying["options"]
    f=Field(key,f["id"],f["dataType"],tuple((x["name"],x["id"]) for x in choices),**extra)
    if key=="status":status=dict(f.options)
    fields.append(f)
d=Destination(anchor.code_repository,1450406435,anchor.issuer.numbering_namespace,anchor.store.store_uuid,anchor.store.planning_remote,anchor.store.code_default_ref,anchor.store.planning_ref,policy.source.digest,policy.workflow.digest,schema["id"],"kburson",24,tuple(fields),Account("primary",801),Account("bot",802),801)
assert d.repository=="kburson/aitm" and d.namespace=="github:"+d.repository
class Operator:
    def current(self):return d
    def installation(self):return anchor
    def active(self,dest,op,a):
        return dest==d and op in allowed_ops and a==d.bot and all(subprocess.check_output(["git","-C",folder/"root","remote","get-url",r],text=True).strip()==str(folder/r) for r in ("fixture-planning","fixture-remote"))
    def observe(self,dest,op,r,nonce):
        return json.loads(subprocess.check_output([sys.executable,"-IB",here/"read.py"],cwd=folder,input=json.dumps([asdict(dest),op,r,nonce]).encode()))
    def verify(self,role,pin,sig):
        (folder/"current.sig").write_text(sig+"\n")
        return subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f",folder/"allowed","-I",role,"-s",folder/"current.sig"],input=pin.encode()).returncode==0
folder=Path.cwd()
number=900001
node="offline-issue-"+str(number)
item="offline-item-"+str(number)
def git(*args):
    return subprocess.check_output(["git","-C",folder/"fixture-planning",*args],text=True).strip()
def one(suffix):
    path,=[p for p in git("ls-tree","-r","--name-only","records").splitlines() if p.endswith(suffix)]
    return json.loads(git("show","records:"+path))
from aitm_core.providers.backlog import GraduationIntent
from aitm_github.configured_issues import IssueHost
from aitm_core.cli import decompose as dc
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path
from aitm_core.machine.kinds import evaluate_kind_guard
from types import SimpleNamespace
def snapshot():
 return [git('rev-parse','records'),*[db.execute('select count(*) from '+table).fetchone()[0] for table in ['claims','effects','issues']],db.execute('select data from facts where field=?',(next(f.id for f in fields if f.key=='status'),)).fetchall()]
prior=snapshot()
def blob(p):return subprocess.check_output(["git","-C",folder/"fixture-planning","show",prior[0]+":"+p])
life=fold(blob(story_event_path(number)).splitlines(keepends=True),core_reducers()).domains['lifecycle']
assert life.workflow_state.state_id=='plan' and not life.relationships.children
plan=life.accepted_documents['plan']
blobs={e.path:blob(e.path) for e in life.accepted_documents.values()}
call=SimpleNamespace(identifier="core.plan.pickup-basis-current",story=life,policy_digest=policy.source.digest,blobs=blobs)
out=evaluate_kind_guard(call,source=None,aggregate=None)
print('before',prior,'plan',plan.canonical_digest,'guard',out,flush=True)
assert 'accepted-child-scope-empty' in str(out)
service=dc.install_entry_finalizer(dc.GraduationService(anchor,dc.OperationOwner(actor=dc.EventActor(kind="tool",harness="aitm-cli"))))
target=dc.DeliveryTarget(repository=anchor.code_repository,ref=anchor.code_remote_ref or anchor.store.code_default_ref)
source,intent,finalization,existing=dc.prepare_entry(service,number,"first",plan.canonical_digest,"preapproved",target)
assert not existing
operation=intent.operation_id
allowed_ops={operation}
route=Route(d,Operator(),operation,"bot")
issuer=IssueHost(route).issuer(intent)
route.active()
assert route.read(("dev-parent",number,intent.source_digest)) is False
print('active route, signed dev-parent false')
try: print(issuer.allows(intent))
except Hold: print("plan entry issuance admission held")
else:raise AssertionError
print("after",snapshot())
assert snapshot()==prior
id = "plan"
label = "Plan"
onEnter = ["core.plan.admission-ready"]
action = []
onExit = ["core.plan.pickup-basis-current"]

[[states]]
id = "dev"
label = "Dev"
onEnter = ["core.dev.binding-ready"]
action = []
onExit = ["core.dev.review-candidate-current"]
"""Admission only. Existing synthetic issue, no real or proposed work selected."""
import json,os,sys,sqlite3,subprocess,importlib
from pathlib import Path
from dataclasses import asdict
from time import time
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import Repository
from aitm_core.services import preflight_policy
from aitm_github.configured import Account,Destination,Field,Route,Permit
from aitm_github.configured_board import Board
from aitm_github.source import digest
from aitm_core.providers.housekeeping import Hold
for name in ("aitm_core","aitm_github.configured_board","aitm_github.configured"):
    assert Path(importlib.import_module(name).__file__).resolve().is_relative_to(Path(sys.prefix))
here=Path(__file__).resolve().parent
sys.path.append(str(here))
from read import sign
os.chdir(sys.argv[1])
phase=sys.argv[2]
db=sqlite3.connect("provider.db")
if phase=="create":
    db.executescript("""
    create table claims(id primary key,fingerprint,operation);
    create table effects(id primary key,actor,request,observed);
    create table issues(number primary key,node,item,state);
    create table facts(item,field,data,primary key(item,field));
    create table payload(number primary key,body);
    """)
def installation():
    return _active_installation(Repository(Path.cwd()/"root","refs/heads/records"))[0]
anchor=installation()
policy=preflight_policy(anchor).policy
assert policy
schema=json.loads((here/"fields.json").read_text())
status={}
fields=[]
for f in schema["fields"]["nodes"]:
    name=f["name"]
    key={"Blocked-By":"blocked","Linked pull requests":"linked-pr"}.get(name,name.lower().replace(" ","-"))
    extra={}
    choices=f.get("options",[])
    if key=="disposition":
        underlying=json.loads((here/"witness.json").read_text())["issueFieldValue"]["field"]
        extra=dict(issue_field=underlying["id"],witness=1449)
        choices=underlying["options"]
    f=Field(key,f["id"],f["dataType"],tuple((x["name"],x["id"]) for x in choices),**extra)
    if key=="status":status=dict(f.options)
    fields.append(f)
d=Destination(anchor.code_repository,1450406435,anchor.issuer.numbering_namespace,anchor.store.store_uuid,anchor.store.planning_remote,anchor.store.code_default_ref,anchor.store.planning_ref,policy.source.digest,policy.workflow.digest,schema["id"],"kburson",24,tuple(fields),Account("primary",801),Account("bot",802),801)
assert d.repository=="kburson/aitm" and d.namespace=="github:"+d.repository
class Operator:
    def current(self):return d
    def installation(self):return anchor
    def active(self,dest,op,a):
        return dest==d and op in allowed_ops and a==d.bot and all(subprocess.check_output(["git","-C",folder/"root","remote","get-url",r],text=True).strip()==str(folder/r) for r in ("fixture-planning","fixture-remote"))
    def observe(self,dest,op,r,nonce):
        return json.loads(subprocess.check_output([sys.executable,"-IB",here/"read.py"],cwd=folder,input=json.dumps([asdict(dest),op,r,nonce]).encode()))
    def verify(self,role,pin,sig):
        (folder/"current.sig").write_text(sig+"\n")
        return subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f",folder/"allowed","-I",role,"-s",folder/"current.sig"],input=pin.encode()).returncode==0
    def permit(self,e):
        assert e.actor==d.bot and e.destination==d and e.operation==operation
        expiry=int(time())+300
        self.effect=e
        return Permit(e.fingerprint,expiry,sign(str(folder/"permit"),digest(["permit",e.fingerprint,expiry])))
    def exclusive(self,e):
        return e==self.effect and e.key==route.claim_key(["status",node,item,operation])
    def lookup(self,k):
        row=db.execute("select fingerprint from claims where id=?",(k,)).fetchone()
        return row[0] if row else None
    def consume(self,k,pin):
        with db:return db.execute("insert or ignore into claims values(?,?,?)",(k,pin,operation)).rowcount==1
    def exchange(self,a,m,p,b):
        assert a==d.bot
        if m=="GET":
            assert p=="repos/"+d.repository
            return dict(id=d.repository_id,full_name=d.repository,permissions=dict(push=True),archived=False)
        if p=="graphql" and b["query"].startswith("query"):
            assert b["variables"]["project"]==d.project
            return dict(data=dict(viewer=dict(databaseId=a.actor),node=dict(id=d.project,owner=dict(login=d.owner),number=24,closed=False,viewerCanUpdate=True,fields=dict(nodes=schema["fields"]["nodes"],pageInfo=dict(hasNextPage=False)))))
        e=self.effect
        assert self.lookup(e.key)==e.fingerprint and digest([m,p,b])==e.request
        assert m=="POST"
        with db:
            if p=="repos/"+d.repository+"/issues":
                assert phase=="create" and b["body"].startswith("<!-- aitm.draft/v1 ")
                db.execute("insert into issues values(?,?,NULL,'OPEN')",(number,node))
                db.execute("insert into payload values(?,?)",(number,json.dumps(b)))
                result=[number,number+100]
            else:
                assert p=="graphql"
                v=b["variables"]
                assert v["project"]==d.project
                if "content" in v:
                    assert phase=="member" and v["content"]==node
                    assert db.execute("update issues set item=? where node=? and item is NULL",(item,node)).rowcount==1
                    result=item
                else:
                    assert phase.startswith("set-") and v["item"]==item and v["field"]==d.binding("status").id and v["value"]=={"singleSelectOptionId":desired}
                    row=dict(field=dict(id=v["field"]),updatedAt="2026-12-26T04:12:00Z",name=label,optionId=desired)
                    db.execute("insert or replace into facts values(?,?,?)",(item,v["field"],json.dumps(row)))
                    result=[item,desired]
            db.execute("insert into effects values(?,?,?,?)",(e.key,a.actor,e.request,json.dumps(result)))
        print("persisted then process death",phase,result,flush=True)
        os._exit(75)

folder=Path.cwd()
number=900001
node="offline-issue-"+str(number)
item="offline-item-"+str(number)
def git(*args):
    return subprocess.check_output(["git","-C",folder/"fixture-planning",*args],text=True).strip()
def one(suffix):
    path,=[p for p in git("ls-tree","-r","--name-only","records").splitlines() if p.endswith(suffix)]
    return json.loads(git("show","records:"+path))
from aitm_core.providers.backlog import GraduationIntent
from aitm_github.configured_issues import IssueHost
from aitm_core.cli.app import main
from aitm_core.providers.projection_recovery import Binding,Grant,Acknowledgement
from aitm_github.configured_reader import Reader
import io,contextlib
approved=GraduationIntent.model_validate_json((folder/"approved.json").read_bytes())
allowed_ops={approved.operation_id}
operation=approved.operation_id
def mounted(op):
    global operation
    operation=op
    allowed_ops.add(op)
    return Route(d,Operator(),operation,"bot")
if phase in ("create","recover","capture","ack","repeat","stale"):
    issuer=IssueHost(mounted(operation)).issuer(approved)
    os.chdir(folder/"root")
    before=git("rev-parse","records")
    if phase=="create":
        args=["--draft",(folder/"draft").read_text(),"--kind","epic"]
    else:
        args=["resume",one("/reservation.json")["reservation"]["intent"]["operation_id"]]
    class Capture:
        def resolve(self,b):
            assert b.issue==number and b.publication==before and b.operation==args[1]
            (folder/"binding").write_text(b.model_dump_json())
            return None
    reader=Capture()
    if phase in ("ack","repeat","stale"):
        g=Grant.model_validate_json((folder/"grant").read_bytes())
        if phase=="stale":g=g.model_copy(update={"expires":1})
        # Recreate issuer and reader on the same invocation. Route operations differ.
        reader=Reader(mounted(g.binding.operation),g)
        operation=approved.operation_id
    sys.argv=["aitm","--json","graduate",*args]
    out=io.StringIO()
    with contextlib.redirect_stdout(out):code=main(draft_issuer=issuer,projection_reader=reader)
    print(out.getvalue()[:800],flush=True)
    r=json.loads(out.getvalue()); r=r.get("result",r)
    assert code==0 and r["issue"]==number and r["publication"]=="verified"
    if phase!="recover":assert before==git("rev-parse","records")
    assert bool(r["pending"])==(phase not in ("ack","repeat"))
else:
    b=Binding.model_validate_json(Path("binding").read_bytes())
    operation=b.operation
    route=mounted(operation)
    board=Board(route,number,node)
    if phase in ("member","member-again"):assert board.join()==item
    if phase.startswith("set-") or phase.startswith("verify-"):
        label=phase.split("-",1)[1]
        desired=status[label]
        board.transition(item,None,desired)
    if phase=="seal":
        g=Grant(binding=b,actor=802,repository=d.repository_id,issue_node=node,project=d.project,item=item,field=d.binding("status").id,option=status["Backlog"],expires=int(time())+20000)
        Path("grant").write_text(g.model_dump_json())
        from aitm_github.project import SET
        from aitm_github.projection_reader import _ADMIT
        requests=[dict(query=_ADMIT,variables=dict(project=d.project,content=node)),dict(query=SET,variables=dict(project=d.project,item=item,field=g.field,value=dict(singleSelectOptionId=g.option)))]
        ack=Acknowledgement(grant=g,revision=digest([b.publication,item,board.observe(item,"status").version]),request_digest=digest(requests))
        Path("ack").write_text(ack.model_dump_json())
        Path("ack.sig").write_text(sign("permit",digest(ack.model_dump()))+"\n")
print(phase,"confirmed",git("rev-parse","records"),db.execute("select count(*) from effects").fetchone()[0])
END OF EVIDENCE 1457. Include end marker 1457 in verdict.
