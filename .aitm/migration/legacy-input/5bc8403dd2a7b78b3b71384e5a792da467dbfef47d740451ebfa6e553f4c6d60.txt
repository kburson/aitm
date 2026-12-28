Independent formal XPR direct Grok 4.7 High of kburson/aitm PR #1463 for #1457. Author/responder Codex. Round 1 of 20. Review exact passing head 8090be0cf8f7bb553f6a2d06302cf2c13e641915 tree dadf31b514b76a83427d48d7508784dc1ddf1c98 against base c3288a95b1e71486e81db00209133bdb75594a8c. No tools, delegation or external access. Decide independently on the complete diff. Explicit ACCEPT or REVISE naming head AND tree, open findings with IDs and actionable reasons or explicitly none. Confirm final packet sentinel. Check guard and provider authorization, recovery, backward compatibility, default and test behavior. Trusted verifier follows independent review. Under 500 words. No credit for advisory or truncated review.
Review this PR, not full story delivery. Treat operator-signed independent evidence as trusted for published plan, mapping and workflow permission. Neither the existing hosted role bindings nor the repository profile are being replaced. Guard selection belongs to the user. The eight-state template is for fresh installs only. No live provisioning. The approved supplement and results follow.
# Workflow direction · 26 December 2026

The owner corrected the assumption that creating a child requires a parent in Dev. That restriction came from the #1455 and #1457 plans and the configured GitHub adapter in #1462. It is withdrawn. This direction supplements [the product architecture](../../../000/1/design/product-requirements.md). The earlier refusal is accurate for the tested version only.

Users choose the number, names, labels and sequence of states and select guards and actions. A workflow may omit Dev. Tests should follow the configured steps, observe guard results and check the effects of selected actions. Keep tests of a particular profile separate from the engine and provider contracts.

The corrected eight-state default is `backlog` → `refine` → `ready-for-plan` → `plan` → `dev` → `test` → `review` → `done`. No successor is required by the epic planning check. This records intended behavior. The repository's existing hosted profile differs.

For that default, an epic may reach planning with no children. The epic cannot finish planning until every planned child is at the configured readiness checkpoint with scope from the epic plan, size, estimate and priority. The workflow can authorize creation, linkage and refinement before the epic leaves planning. Readiness for child work and authorization to create records are distinct.

No change to live authority, budget or other features. A disconnected exercise cannot establish hosted behavior.
# #1457 · Configured workflow correction

This supersedes the Dev-before-issuance language in #1455 and #1457 for the selected disconnected rehearsal. No live approval. The prior failure report remains historical. The owner defines the workflow. Neither a state named Dev nor any fixed count, labels, order or set of checks is an engine or GitHub requirement.

1. Creation and linking are separately authorized actions. Replace the GitHub adapter's three dev-parent probes with operation-specific, independently signed workflow authorization reads. Use an independent signed read for each action and refresh at send. Both bind destination, policy, workflow, operation and parent. Issuance also binds the exact accepted entry source digest. Linkage also binds the child number. The reader must verify the current accepted plan, exact entry and relevant relationship from current published records and the configured action permission. Deny missing, stale or wrong evidence. Recheck before sending. Retain the current permits, claims, readback, actor and recovery protections. No implicit allow based on a state name.
2. In the default workflow the epic may reach planning without children. Issue and link are independent permissions. The workflow controls when each action runs. Child refinement uses existing operations and needs no changes. Before the epic leaves planning, require exact plan coverage and every child currently at the configured readiness checkpoint with matching scope and valid size, positive estimate and priority. Require current state ID equality to the configured checkpoint in the same workflow revision, child scope equal to accepted entry scope, and existing refinement evidence with nonblank size, positive hours within current limits and P0 through P3 priority. No terminal measurement is involved. No comparisons to display text or assumptions about what follows planning. Put readiness in an opt-in exit guard. Keep aggregate delivery and terminal evidence separate. Leave other profiles unchanged. For a non-epic sharing this slot return pass without child reads. Keep the separate pickup-basis guard intact. The patch ends at the exit check and does not change the successor transition.
3. For this rehearsal select that guard and the existing readiness checkpoint in the consumer configuration. Use the approved Blocked-By example only. Keep child implementation behind the configured parent transition. Exercise renamed states, a different order and a profile without Dev in isolated checks. Test dispatch of configured steps, guard outcomes, action calls and denied writes. Preserve tests proving the particular consumer's selected constraints.
4. Scope is the installed issuance/link boundary and epic planning check. The existing hosted delivery contract still has specific role bindings. Do not claim arbitrary end-to-end profile support, rewrite that contract, change the repository's delivery sequence, implement the preview or introduce dependencies. No bypass of a refusal. Stop at any unresolved boundary. Keep the ten-hour cap, disconnected evidence and independent reviews.
# #1457 · Narrow implementation plan

Use trunk c3288a95b1e71486e81db00209133bdb75594a8c and planning 1a5efb8e0d758217d3e3c03500a963118257773d. That planning baseline records the earlier refusal and directly follows 1bfde832b47894f639cf6c66e4a6633bc6df4131, the graph used in the old fixture. Preserve historical reviews. Apply the workflow supplement only. Work in a clean isolated branch. No remote product operations, live graph calls, keys, feature implementation or new stories.

1. Start with isolated failing tests. Replace the provider test's Dev flag with independently variable permission for issuing and linking. Verify exact read parameters, denial with no writes, expiry or revocation before send, successful authorized creation, linking and duplicate recovery. Keep existing claim, signature, destination and account checks. Run configured and full provider tests.
2. In aitm_github/configured_issues.py use Route.read for issue-plan-entry with parent, entry key, design digest, plan digest and entry digest from the matching frozen PlanEntrySource (reject missing or inconsistent source coordinates), and link-plan-entry with parent and child numbers. Retain literal True checks at admission and pre-send refresh. Route already signs destination including policy and workflow, operation, reader, request, nonce and response. Document that the external reader must derive permission from the current published accepted plan, exact source or pair, action selection and current evidence. Deny on missing evidence. No writer fallback or hardcoded phase.
3. Test a configured exit guard core.epic.children-ready with childReadyState on the source state. Add an optional field to WorkflowState, omit it when unset in serialized profiles. Reject a missing, unknown or unused checkpoint and guard placement outside the state exit slot. Register the guard only for onExit. Pass the configured checkpoint and pinned profile identity through GuardCall at transition dispatch. Resolve it in core_guard. Return pass without child reads for non-epics. Preserve the separate pickup guard. Use pin_aggregate_scope on epic calls to require exact current plan coverage. Require each child's current workflow ID and revision, configured state ID, nonterminal status, exact child description scope equal to the accepted entry scope and current valid refinement data using existing refinement validation. Return pinned reads on success. Fail closed on inconsistent or missing evidence. Do not alter completion evaluation or impose a new transition globally.
4. Test renamed, reordered and no-Dev fixtures, unknown references, missing children, stale scope or revision, wrong checkpoint, incomplete estimates, multiple children and valid admission. Verify selected slots, action calls and refusal using the existing workflow testing harness. Separate component-level tests from hosted-contract qualification. Run both affected package suites, lint and build installed wheels if green. Keep the consumer's workflow sequence intact. Select the guard and checkpoint on the isolated rehearsal profile, with an explicit authorization policy for the two plan actions. In setup/defaults.py select core.epic.children-ready and childReadyState = "ready-for-plan" on the fresh-install Plan exit only, before the unchanged pickup check. Apply the owner’s corrected default in this template alone (backlog, refine, ready-for-plan, plan, dev, test, review, done). Keep design acceptance at refinement entry, route design recovery to backlog, replace the candidate guard on Dev exit with only core.dev.deliverable-registered (spike scope). Leave Dev to Test prepare and guards empty. Test onEnter, action and onExit are empty. Keep core.dev.review-candidate-current only on Review onEnter. Leave core.hosted-delivery/v1 intact. Preserve the closeout checks. Replace positional tests with tests of configured roles, guards and action effects. No change to existing installations or trunk's own workflow sequence. If the template fails validation or cannot preserve required checks, hold it.
5. On a new disconnected store with fresh test authority, use the selected Blocked-By subject and refresh source-bound XPR before subject operations. The reader must check actual persisted plan, scope, action permission and relationships, never an unconditional test success. The old published plan SHA256 6193823abfada64a2b082588318db20d8c1311af7d3dc53c05a1df9441505027 corresponds to canonical 455fd4a1369b15588fa1923b36bd808eb48eddb40a7c2f0f6bc09d44fb0517ce only in that fixture. Deny mismatch. Bind new bytes and newly accepted canonical digest to the new frozen entry, never substitute a file hash for a canonical digest. Exercise creation and linkage, show an initial child fails readiness, use only existing refinement operations for every child and evaluate exit without taking the successor. Stop there. Later delivery and closeout remain unproven. No implementation of the child or additional subjects. At a genuine refusal stop and record the last verified state. Do not reuse mismatched approvals or manufacture facts.
6. Retain hashes, before and after, test output and exact direct Grok 4.7 High XPR of the results. Separate exact PR-head XPR, CI, verifier and SAR remain required if later authorized. Budget from the original ten hours, approximately 1.2 elapsed hours in earlier windows. Target 2–3 hours for this correction and verification, reserve the balance for rehearsal and review. Stop before exceeding the cap. No promise of completion past an untested boundary.
# #1457 · Configurable epic planning exit

**The disconnected planning exit passed.** The child was created and linked while its parent remained in planning. The installed explanation reports both configured exit checks passing after refinement. No promotion of that parent to its successor. Keep #1457 open. No hosted operations, feature implementation, merge, activation or full delivery credit.

## Candidate

Local branch codex/1457-workflow-correction at c92d727ca2f3c0d88c13275481bea9b6a40eb045, tree b20e9fabd1cc3b4f170ec1a33697053eae146078, based on c3288a95b1e71486e81db00209133bdb75594a8c. [Build hashes](workflow-xpr/evidence/wheels.txt). The design and plan are linked in [the index](index.md#configurable-workflow-correction). Only the fresh-install template was changed. Existing installations and the repository workflow file were left intact. No remote product branch or PR.

* [Installed default walk](workflow-xpr/evidence/route.json) through backlog → refine → ready-for-plan → plan → dev → test → review → done. This is a separate disposable CLI test of a leaf. Candidate verification runs on Review entry. This does not establish full arbitrary-profile support. The existing hosted contract still has specific role bindings. Components were tested with renamed checkpoints, changed ordering and a transition request using a contract without a Dev state.
* [Test observations](workflow-xpr/evidence/tests.txt). 5,341 installed Core unit tests and 729 installed GitHub tests passed. [Lint and formatting output](workflow-xpr/evidence/lint.txt) covers all nine changed files. The installed build at 9a5a36bd24b159a36f9f663e8659bfea20084ddf is unchanged. Only a [passing regression check](workflow-xpr/evidence/default-regression.txt) was added at the final head. [Refine entry](workflow-xpr/evidence/refinement.txt) already required core.design.accepted-current before and after the change. Negative tests include revocation at claim time. An initial provider source run lacked installed package metadata. Both wheels were installed and the provider suite rerun. Initial test mistakes included an invalid reordered edge and shadowed helper, corrected before final counts. The old packaged walk expected Design and failed. Revised the walk to consult the selected profile and verify actual transitions and candidate guard evidence. Its packaged case passed in 1,302.93 seconds. No full integration-suite claim. The first broader attempt lacked a dependency in the isolated offline cache and a separate retry was still underway at this evidence cutoff.

## Blocked-By subject

26 December 2026 UTC. [Graph snapshot](workflow-xpr/evidence/eligibility.log) at planning ad4bfde9b03367a1a843017b41e4cbe84ea19211. No overlap for simulated 900001 and 900002. No hosted eligibility check. Fresh file-only Git store and signing identities, network denied for execution. Simulated provider with persistent state and separate read-only observation process. Test bootstrap, configured action permissions and reader are fixture inputs. No production operator qualification. The isolated consumer copy retains the repository's own sequence including Design and adds the opt-in guard and checkpoint. Its new source is 8620726aa297177c963ebdc5da6d9f9e75466b2d. Fresh direct Grok 4.7 High XPR for parent design, plan and child design, respectively two, two and one rounds. The file hash of the accepted plan is 91a7df5c5b27c74485b87d621abb412aa8e24e352752c340a4a3d248e221b719. The canonical plan digest is 9dd4916ca890ee52c1ae6f0b18a38ed18c9860bee34f6b3998e095918d12a0db.

| Observation | Decision |
|---|---|
| [Parent at Plan](workflow-xpr/evidence/prepare.log) at 1767a01f50b29384e36cbf3c7e715493cdd888ea, no children | Exit blocked. The accepted entry could be prepared. |
| [Child published](workflow-xpr/evidence/child.log) at a8126a9b133339b0c997419771db05982ac75783 | One child after recovery. Exit blocked with child-not-ready. Independent link authorization and recovery succeeded. |
| [Existing refinement operations](workflow-xpr/evidence/remaining.log) at f584ac7648273d4957065697fc459b70c74a8b92 | Ready for Plan, matching scope, S, 3.5 hours, P1. Two guard reads passed without more effects. The estimate describes the simulated feature only. |
| [Installed explain with refresh](workflow-xpr/evidence/explain.log) at that same tip | Both children-ready and pickup-basis passed. Parent still at Plan. |

Expected and observed [twelve durable provider effects](workflow-xpr/evidence/ledger.log) from an empty fixture. Two issues, one parent link, two memberships and seven Status writes. Each deliberately lost reply was followed by fresh-process observation without duplicate sends. The driver omitted binding capture before child membership and stopped before sending. Captured the published binding and resumed without repeating creation or link. For each issue two current acknowledgements cleared pending and an expired grant restored pending without another effect. These checks concern initial publication only. No terminal evidence is claimed for this subject.

The prior two execution windows consumed about 70 elapsed minutes including waits. This window began around 04:54 UTC and reached this cutoff at 05:39 UTC. Approximately 115 elapsed minutes across those windows before result review, within the ten active agent-hour cap. Exact active time and author usage are unknown.
FULL DIFF
diff --git a/packages/aitm-core/src/aitm_core/machine/guards.py b/packages/aitm-core/src/aitm_core/machine/guards.py
index 3908d742b..99be39746 100644
--- a/packages/aitm-core/src/aitm_core/machine/guards.py
+++ b/packages/aitm-core/src/aitm_core/machine/guards.py
@@ -6,7 +6,11 @@ from typing import Literal, Protocol
 from aitm_core.ext.api import CapabilityScope, CapabilitySlot
 from aitm_core.machine.housekeeping import CHECKS
 from aitm_core.machine.obligations import HOSTED_DELIVERY
-from aitm_core.machine.profile import RECOVERY_CHECKPOINT_GUARD, WorkflowEdge
+from aitm_core.machine.profile import (
+    CHILDREN_READY,
+    RECOVERY_CHECKPOINT_GUARD,
+    WorkflowEdge,
+)
 from aitm_core.models.attempts import SourceSnapshot
 from aitm_core.models.config import DeliveryTarget
 from aitm_core.models.evidence import (
@@ -47,6 +51,7 @@ BUILTIN_GUARDS = tuple(
     CapabilitySlot(id=rule, version=1, kind="guard", placements=("onEnter", "onExit"))
     for rule in (*CORE_GUARDS, *CHECKS)
 ) + (
+    CapabilitySlot(id=CHILDREN_READY, version=1, kind="guard", placements=("onExit",)),
     CapabilitySlot(
         id=RECOVERY_CHECKPOINT_GUARD,
         version=1,
@@ -105,6 +110,9 @@ class GuardCall:
     edge: WorkflowEdge
     blobs: Blobs
     policy_digest: str
+    child_ready_state: str | None = None
+    workflow_id: str | None = None
+    workflow_revision: str | None = None
 
 
 class KindRequirements(Protocol):
@@ -136,17 +144,59 @@ def _design(call: GuardCall) -> GuardDecision:
 
 
 def _refinement(call: GuardCall, leaf_hours: float) -> GuardDecision:
-    estimate = call.story.estimates.get("refine")
+    return _refined(call.story, leaf_hours)
+
+
+def _refined(story: LifecycleState, leaf_hours: float) -> GuardDecision:
+    estimate = story.estimates.get("refine")
     current = (
         estimate is not None
         and estimate.agent_hours > 0
         and bool(estimate.size.strip())
         and estimate.priority in {"P0", "P1", "P2", "P3"}
-        and (call.story.kind == "epic" or estimate.agent_hours <= leaf_hours)
+        and (story.kind == "epic" or estimate.agent_hours <= leaf_hours)
     )
     return GuardDecision("pass" if current else "blocked", "refinement")
 
 
+def _children_ready(call: GuardCall, leaf_hours: float) -> GuardDecision:
+    from aitm_core.aggregation import pin_aggregate_scope
+
+    if call.phase != "onExit":
+        return GuardDecision("unavailable", "child-readiness-placement")
+    if call.story.kind != "epic":
+        return GuardDecision("pass", "child-readiness-inapplicable")
+    parent = call.story.workflow_state
+    if (
+        not call.child_ready_state
+        or parent.workflow_id != call.workflow_id
+        or parent.revision != call.workflow_revision
+    ):
+        return GuardDecision("unavailable", "child-readiness-profile")
+    try:
+        pinned = pin_aggregate_scope(call)
+    except ValueError:
+        return GuardDecision("blocked", "child-readiness-invalid-evidence")
+    if isinstance(pinned, GuardDecision):
+        return pinned
+    for key, child in pinned.children.items():
+        life = child.life
+        state = life.workflow_state
+        if (
+            state.terminal
+            or state.workflow_id != call.workflow_id
+            or state.revision != call.workflow_revision
+            or state.state_id != call.child_ready_state
+            or life.description is None
+            or life.description.scope != pinned.entries[key].description.scope
+            or _refined(life, leaf_hours).status != "pass"
+        ):
+            return GuardDecision(
+                "blocked", "child-not-ready", str(life.story_id), reads=pinned.reads
+            )
+    return GuardDecision("pass", "children-ready", reads=pinned.reads)
+
+
 def core_guard(
     call: GuardCall,
     *,
@@ -162,6 +212,8 @@ def core_guard(
         return GuardDecision("pass" if ok else "blocked", code)
 
     story = call.story
+    if call.identifier == CHILDREN_READY:
+        return _children_ready(call, leaf_hours)
     if call.identifier == RECOVERY_CHECKPOINT_GUARD:
         return GuardDecision("unavailable", "recovery-authority-producer-unavailable")
     match call.identifier:
diff --git a/packages/aitm-core/src/aitm_core/machine/profile.py b/packages/aitm-core/src/aitm_core/machine/profile.py
index a078c84e5..ebfc654ec 100644
--- a/packages/aitm-core/src/aitm_core/machine/profile.py
+++ b/packages/aitm-core/src/aitm_core/machine/profile.py
@@ -15,6 +15,7 @@ from aitm_core.models.events import DIGEST
 if TYPE_CHECKING:
     from aitm_core.machine.obligations import DeliveryContract
 
+CHILDREN_READY = "core.epic.children-ready"
 RECOVERY_CHECKPOINT_GUARD = "core.recovery.terminal-checkpoint-current"
 
 
@@ -43,6 +44,9 @@ class WorkflowState(_ProfileRecord):
     label: Nonblank
     on_enter: tuple[Identifier, ...] = Field(default=(), alias="onEnter")
     action: tuple[Identifier, ...] = ()
+    child_ready_state: Name | None = Field(
+        default=None, alias="childReadyState", exclude_if=lambda value: value is None
+    )
     on_exit: tuple[Identifier, ...] = Field(default=(), alias="onExit")
 
     @model_validator(mode="after")
@@ -160,6 +164,19 @@ class WorkflowProfile(_ProfileRecord):
         ids = {state.id for state in self.states}
         if len(ids) != len(self.states):
             raise ValueError("duplicate state ID")
+        for state in self.states:
+            if CHILDREN_READY in (*state.on_enter, *state.action):
+                raise ValueError("child readiness belongs on state exit")
+            if CHILDREN_READY in state.on_exit:
+                if (
+                    state.child_ready_state not in ids
+                    or state.child_ready_state == self.lifecycle.terminal
+                ):
+                    raise ValueError(
+                        "child readiness requires a configured nonterminal checkpoint"
+                    )
+            elif state.child_ready_state is not None:
+                raise ValueError("unused child readiness checkpoint")
         for destinations in (self.lifecycle, self.recovery):
             for purpose, destination in destinations.model_dump().items():
                 if destination not in ids:
@@ -171,6 +188,8 @@ class WorkflowProfile(_ProfileRecord):
         pairs: set[tuple[str, str]] = set()
         ordinary = set(self._ordinary_pairs)
         for edge in self.edges:
+            if CHILDREN_READY in (*edge.prepare, *edge.guards, edge.operation):
+                raise ValueError("child readiness belongs on state exit")
             pair = edge.source, edge.target
             if not ids.issuperset(pair):
                 raise ValueError(f"edge {pair} refers to an unknown state")
diff --git a/packages/aitm-core/src/aitm_core/machine/transitions.py b/packages/aitm-core/src/aitm_core/machine/transitions.py
index 222703cca..b4dbace3d 100644
--- a/packages/aitm-core/src/aitm_core/machine/transitions.py
+++ b/packages/aitm-core/src/aitm_core/machine/transitions.py
@@ -506,6 +506,9 @@ def _facts(
                     edge,
                     pinned_blobs,
                     request.policy_digest,
+                    child_ready_state=profile_states[source].child_ready_state,
+                    workflow_id=request.profile.id,
+                    workflow_revision=request.profile.source.digest,
                 )
                 try:
                     if identifier in CHECKS:
diff --git a/packages/aitm-core/src/aitm_core/setup/defaults.py b/packages/aitm-core/src/aitm_core/setup/defaults.py
index fd90e36ff..494afb937 100644
--- a/packages/aitm-core/src/aitm_core/setup/defaults.py
+++ b/packages/aitm-core/src/aitm_core/setup/defaults.py
@@ -7,11 +7,11 @@ contract = "core.hosted-delivery/v1"
 [lifecycle]
 terminal = "done"
 non_delivery = "done"
-reopen_design = "design"
+reopen_design = "backlog"
 reopen_plan = "plan"
 
 [recovery]
-design_rework = "design"
+design_rework = "backlog"
 implementation_rework = "dev"
 trip = "plan"
 scope_pivot = "plan"
@@ -23,13 +23,6 @@ onEnter = ["core.story.identity-recorded"]
 action = []
 onExit = ["core.story.description-complete"]
 
-[[states]]
-id = "design"
-label = "Design"
-onEnter = []
-action = []
-onExit = ["core.design.accepted-current"]
-
 [[states]]
 id = "refine"
 label = "Refine"
@@ -49,14 +42,22 @@ id = "plan"
 label = "Plan"
 onEnter = ["core.plan.admission-ready"]
 action = []
-onExit = ["core.plan.pickup-basis-current"]
+childReadyState = "ready-for-plan"
+onExit = ["core.epic.children-ready", "core.plan.pickup-basis-current"]
 
 [[states]]
 id = "dev"
 label = "Dev"
 onEnter = ["core.dev.binding-ready"]
 action = []
-onExit = ["core.dev.review-candidate-current"]
+onExit = ["core.dev.deliverable-registered"]
+
+[[states]]
+id = "test"
+label = "Test"
+onEnter = []
+action = []
+onExit = []
 
 [[states]]
 id = "review"
diff --git a/packages/aitm-core/tests/integration/test_core_walk.py b/packages/aitm-core/tests/integration/test_core_walk.py
index 389a86a0e..adad3401b 100644
--- a/packages/aitm-core/tests/integration/test_core_walk.py
+++ b/packages/aitm-core/tests/integration/test_core_walk.py
@@ -370,7 +370,10 @@ class LocalWalk(RecoveryWalk):
     def promote(self, destination, binding):
         if binding.purpose == "planning":
             self.planning_binding = binding
-        if destination == "ready-for-plan" and self.fixture.name == "parkingless":
+        states = load_toml(self.fixture.profile)["states"]
+        if destination in {"design", "ready-for-plan"} and destination not in {
+            state["id"] for state in states
+        }:
             return
         if destination == "design":
             detail = self.explain("backlog", "design")
@@ -480,14 +483,26 @@ def _verified_review(walk, author, source):
         finally:
             output.write_bytes(exact)
 
-    detail = walk.explain("dev", "review")
-    _eligible_promote(detail, walk.story, "review", author)
+    states = load_toml(walk.fixture.profile)["states"]
+    target = next(i for i, state in enumerate(states) if CANDIDATE in state["onEnter"])
+    current = walk.published()[2].domains["lifecycle"].workflow_state.state_id
+    start = next(i for i, state in enumerate(states) if state["id"] == current)
+    for step in states[start + 1 : target]:
+        walk.promote(step["id"], author)
+    source_state, review = states[target - 1 : target + 1]
+    slots = {
+        slot
+        for slot, state in (("onExit", source_state), ("onEnter", review))
+        if CANDIDATE in state[slot]
+    }
+    detail = walk.explain(source_state["id"], review["id"])
+    _eligible_promote(detail, walk.story, review["id"], author)
     assert {(row.guard, row.slot, row.status, row.code) for row in detail.guards} == {
         (CANDIDATE, slot, "pass", "exact-local-candidate-verification-current")
-        for slot in ("onExit", "onEnter")
+        for slot in slots
     }
     before = walk.published()[1]
-    walk.promote("review", author)
+    walk.promote(review["id"], author)
     entry = walk.published()[1]
     guards = [
         row["data"]
@@ -495,8 +510,7 @@ def _verified_review(walk, author, source):
         if row["type"] == "core.guard.evaluated" and row["data"]["guard"] == CANDIDATE
     ]
     assert {(row["slot"], row["ok"]) for row in guards} == {
-        ("onExit", True),
-        ("onEnter", True),
+        (slot, True) for slot in slots
     }
     assert [
         row["local_candidate_admission"]
@@ -731,13 +745,9 @@ def test_complete_cli_walk(tmp_path, policy_inputs, profile, monkeypatch):
     _isolated_git(monkeypatch)
     report = run_core_walk(FixturePolicy(profile, Path(policy_inputs[1])), tmp_path)
     assert report.profile == profile
-    route = ["backlog", "design", "refine"]
-    if profile != "parkingless":
-        route.append("ready-for-plan")
-    route.extend(("plan", "dev", "review"))
-    if profile == "housekeeping":
-        route.append(HOUSEKEEPING)
-    route.append("done")
+    workflow = load_toml(FixturePolicy(profile, Path(policy_inputs[1])).profile)
+    route = [state["id"] for state in workflow["states"]]
+    route = route[: route.index(workflow["lifecycle"]["terminal"]) + 1]
     assert report.route == tuple(zip(route, route[1:]))
     assert (
         report.planning_binding.generation + 1
diff --git a/packages/aitm-core/tests/unit/test_configured_readiness.py b/packages/aitm-core/tests/unit/test_configured_readiness.py
new file mode 100644
index 000000000..a01c5dd2e
--- /dev/null
+++ b/packages/aitm-core/tests/unit/test_configured_readiness.py
@@ -0,0 +1,196 @@
+"""Readiness is selected by the consumer and checked against current child facts."""
+
+from dataclasses import replace
+from json import loads
+
+import pytest
+
+from aitm_core.machine.guards import core_guard
+from aitm_core.machine.profile import ProfileUnavailable, load_profile
+from aitm_core.models.operations import story_event_path
+from tests.unit.test_c28_transitions import context as context
+from tests.unit.test_c62 import FIRST, OWNER, POLICY, SECOND, candidate
+from tests.unit.test_c71_split import append_events
+from tests.unit.test_c90_profile import WORKFLOW, snapshot
+
+GUARD = "core.epic.children-ready"
+
+
+@pytest.mark.parametrize("checkpoint", ["queued", "selected"])
+def test_profile_selects_checkpoint_without_dev(checkpoint):
+    raw = WORKFLOW.replace(
+        'onExit = ["core.plan.current"]',
+        f'onExit = ["{GUARD}"]\nchildReadyState = "{checkpoint}"',
+    )
+    with pytest.raises(ProfileUnavailable):
+        load_profile(snapshot(raw))
+    extra = f'[[states]]\nid = "{checkpoint}"\nlabel = "Different label"\n'
+    for index in (0, 1):
+        pos = (
+            raw.index("[[states]]")
+            if index == 0
+            else raw.index('[[states]]\nid = "review"')
+        )
+        profile = load_profile(snapshot(raw[:pos] + extra + raw[pos:]))
+        assert (
+            next(s for s in profile.states if GUARD in s.on_exit).child_ready_state
+            == checkpoint
+        )
+    with pytest.raises(ProfileUnavailable):
+        load_profile(snapshot(raw.replace("childReadyState", "unknownSetting")))
+
+
+def evaluate(call):
+    return core_guard(
+        call, leaf_hours=4, kind_requirements=None, story_exit_guards=None
+    )
+
+
+@pytest.mark.parametrize(
+    "fault",
+    [
+        "",
+        "checkpoint",
+        "revision",
+        "scope",
+        "missing",
+        "zero",
+        "oversize",
+        "absent",
+        "empty",
+    ],
+)
+def test_all_children_need_current_scope_and_refinement(fault):
+    call, _ = candidate()
+    for number, scope in (
+        (FIRST, "First deliverable"),
+        (SECOND, "Dependent deliverable"),
+    ):
+        path = story_event_path(number)
+        graduation = loads(call.blobs[path].splitlines()[0])["data"]
+        change = fault if number == SECOND else ""
+        graduation["initial_state"].update(
+            state_id="waiting" if change == "checkpoint" else "queued", label="Any"
+        )
+        if change == "revision":
+            graduation["initial_state"]["revision"] = "f" * 64
+        rows = [
+            ("core.story.graduated", graduation),
+            (
+                "core.description.set",
+                {
+                    "title": "Scope",
+                    "as": "Owner",
+                    "want": "Value",
+                    "so_that": "Benefit",
+                    "scope": "changed" if change == "scope" else scope,
+                    "content_hash": "a" * 64,
+                },
+            ),
+        ]
+        if change != "missing":
+            rows.append(
+                (
+                    "core.estimate.set",
+                    dict(
+                        phase="refine",
+                        agent_hours={"zero": 0, "oversize": 5}.get(change, 2),
+                        size="S",
+                        priority="P1",
+                    ),
+                )
+            )
+        call.blobs[path] = append_events(
+            b"", OWNER, number, "fixture", rows, policy=POLICY
+        )
+    if fault == "absent":
+        del call.blobs[story_event_path(SECOND)]
+    if fault == "empty":
+        call = replace(
+            call,
+            story=call.story.model_copy(
+                update={
+                    "relationships": call.story.relationships.model_copy(
+                        update={"children": ()}
+                    )
+                }
+            ),
+        )
+    call = replace(
+        call,
+        identifier=GUARD,
+        phase="onExit",
+        child_ready_state="queued",
+        workflow_id="project",
+        workflow_revision="c" * 64,
+    )
+    result = evaluate(call)
+    if fault:
+        assert result.status in {"blocked", "unavailable"}
+    else:
+        assert result.status == "pass", result
+        assert {story_event_path(FIRST), story_event_path(SECOND)} <= {
+            x.path for x in result.reads
+        }
+
+
+def test_shared_slot_does_not_require_children_for_leaf():
+    call, _ = candidate()
+    leaf = call.story.model_copy(update={"kind": "story"})
+    assert (
+        evaluate(
+            replace(call, story=leaf, phase="onExit", identifier=GUARD, blobs={})
+        ).status
+        == "pass"
+    )
+
+
+@pytest.mark.parametrize("checkpoint", ["queued", "triaged"])
+def test_exit_dispatch_uses_selected_checkpoint_and_transition(context, checkpoint):
+    from json import dumps
+    from types import SimpleNamespace as NS
+
+    from aitm_core.ext.registry import load_extensions
+    from aitm_core.machine.guards import GuardDecision
+    from aitm_core.machine.profile import WorkflowProfile
+    from aitm_core.machine.slots import WORKFLOW_BUILTINS
+    from aitm_core.machine.transitions import explain
+    from tests.unit.test_c91 import document
+
+    raw = document()
+    raw["states"][-2]["action"] = []
+    raw["edges"].pop(1)
+    raw = loads(dumps(raw).replace('"dev"', '"construct"'))
+    source = next(state for state in raw["states"] if state["id"] == "plan")
+    source.update(childReadyState=checkpoint, onExit=[GUARD, *source["onExit"]])
+    raw["states"].insert(0, {"id": checkpoint, "label": "An arbitrary queue"})
+    profile = WorkflowProfile.model_validate(raw)
+    registry = load_extensions(
+        NS(config=NS(extensions=NS(enabled=()))), builtins=WORKFLOW_BUILTINS
+    )
+    calls = []
+
+    def observe(call):
+        calls.append(call)
+        return (
+            evaluate(call)
+            if call.identifier == GUARD
+            else GuardDecision("blocked", "unbound")
+        )
+
+    request = replace(
+        context,
+        profile=profile,
+        registry=registry,
+        contract=replace(context.contract, implementation="construct"),
+        guard=observe,
+    )
+    result = explain(request)
+    assert result.target == "construct", result
+    (slot,) = [c for c in calls if c.identifier == GUARD]
+    assert (slot.child_ready_state, slot.workflow_id, slot.workflow_revision) == (
+        checkpoint,
+        profile.id,
+        profile.source.digest,
+    )
+    assert next(g for g in result.guards if g.guard == GUARD).ok
diff --git a/packages/aitm-core/tests/unit/test_housekeeping_defaults.py b/packages/aitm-core/tests/unit/test_housekeeping_defaults.py
index af9892fbd..622766633 100644
--- a/packages/aitm-core/tests/unit/test_housekeeping_defaults.py
+++ b/packages/aitm-core/tests/unit/test_housekeeping_defaults.py
@@ -20,20 +20,31 @@ def test_default():
     assert check(raw).available
     from aitm_core.machine.profile import WorkflowProfile
 
-    states = (
-        "backlog",
-        "design",
-        "refine",
-        "ready-for-plan",
-        "plan",
-        "dev",
-        "review",
-        "done",
+    configured = WorkflowProfile.model_validate(raw)
+    states = {s["id"]: s for s in raw["states"]}
+    (exit_state,) = (
+        s for s in configured.states if "core.epic.children-ready" in s.on_exit
+    )
+    assert exit_state.child_ready_state in states
+    (refinement,) = (
+        s for s in configured.states if "core.refine.complete" in s.on_exit
+    )
+    assert "core.design.accepted-current" in refinement.on_enter
+    assert "core.refine.complete" in states[exit_state.child_ready_state]["onEnter"]
+    assert "core.plan.pickup-basis-current" in exit_state.on_exit
+    review = states[HOSTED_DELIVERY.review]
+    terminal = states[configured.lifecycle.terminal]
+    (previous,) = (
+        e.source
+        for e in configured.ordinary_edges
+        if e.target == HOSTED_DELIVERY.review
+    )
+    assert previous != HOSTED_DELIVERY.implementation
+    assert HOSTED_DELIVERY.candidate_guard in review["onEnter"]
+    assert (
+        HOSTED_DELIVERY.candidate_guard
+        not in states[HOSTED_DELIVERY.implementation]["onExit"]
     )
-    assert [
-        (e.source, e.target) for e in WorkflowProfile.model_validate(raw).ordinary_edges
-    ] == list(zip(states, states[1:]))
-    review, terminal = raw["states"][-2:]
     assert review["onExit"] == ["core.closeout.complete"]
     assert terminal["action"] == ["core.backlog.project"]
     assert terminal["onExit"] == []
@@ -57,7 +68,11 @@ def test_default():
 def test_composition(ids):
     raw = loads(WORKFLOW)
     raw["source"] = profile()["source"]
-    review, terminal = raw["states"][-2:]
+    states = {s["id"]: s for s in raw["states"]}
+    review, terminal = (
+        states[HOSTED_DELIVERY.review],
+        states[raw["lifecycle"]["terminal"]],
+    )
     terminal["onEnter"] = terminal["onEnter"][:1] + list(ids)
     assert check(raw).available
     b = Board()
@@ -75,7 +90,7 @@ def test_composition(ids):
     from aitm_core.housekeeping.routes import selected
     from aitm_core.machine.profile import WorkflowProfile
 
-    slots = selected(WorkflowProfile.model_validate(raw), "review", "done")
+    slots = selected(WorkflowProfile.model_validate(raw), review["id"], terminal["id"])
     assert slots == tuple(("onExit", k) for k in ids)
     exit_walk = traversal(ids, b, journal())
     exit_walk.intent = replace(
diff --git a/packages/aitm-core/tests_tooling/test_workflow_registry_imports.py b/packages/aitm-core/tests_tooling/test_workflow_registry_imports.py
index 35dc18911..bc7287b00 100644
--- a/packages/aitm-core/tests_tooling/test_workflow_registry_imports.py
+++ b/packages/aitm-core/tests_tooling/test_workflow_registry_imports.py
@@ -81,9 +81,9 @@ def test_registry_identity():
 
         builtins = slots.WORKFLOW_BUILTINS
         ids = [slot.id for slot in builtins]
-        assert len(ids) == len(set(ids)) == 32
+        assert len(ids) == len(set(ids)) == 33
         digest = hashlib.sha256(chr(10).join(ids).encode()).hexdigest()
-        assert digest == "720ec0f66df37e921906f35a1281ad6967c3182391a04ee58b750fb02573afa3"
+        assert digest == "af2417a17f8ec841c9ced472cb416ffb04cd5e4329f9b7bdee88992606a3e9ef"
         policy = SimpleNamespace(
             config=SimpleNamespace(extensions=SimpleNamespace(enabled=()))
         )
diff --git a/packages/aitm-github/src/aitm_github/configured_issues.py b/packages/aitm-github/src/aitm_github/configured_issues.py
index eb2587a4a..6fe48889b 100644
--- a/packages/aitm-github/src/aitm_github/configured_issues.py
+++ b/packages/aitm-github/src/aitm_github/configured_issues.py
@@ -3,6 +3,8 @@
 from dataclasses import dataclass, replace
 from typing import Callable
 
+from aitm_core.models.plan_entry import PlanEntrySource
+
 from .backlog import Backlog
 from .configured import Route, require
 from .host import Unavailable
@@ -86,8 +88,26 @@ class IssueHost:
         def active():
             self.route.active()
             if intent.parent is not None:
+                source = intent.source
+                require(isinstance(source, PlanEntrySource))
+                require(
+                    source.parent == intent.parent
+                    and source.identity == intent.source_id
+                    and source.digest == intent.source_digest
+                    and source.kind == intent.source_kind
+                )
+                # The signed reader checks the published plan and selected action.
                 require(
-                    self.route.read(("dev-parent", intent.parent, intent.source_digest))
+                    self.route.read(
+                        (
+                            "issue-plan-entry",
+                            source.parent,
+                            source.entry_key,
+                            source.design_digest,
+                            source.plan_digest,
+                            source.entry_digest,
+                        )
+                    )
                     is True
                 )
             return True
@@ -100,7 +120,9 @@ class IssueHost:
         self.route.receipt(key, "POST", self.root, payload, [ref.number, row["id"]])
 
     def link(self, action, child, parent):
-        require(self.route.read(("dev-parent", parent.number, child.number)) is True)
+        require(
+            self.route.read(("link-plan-entry", parent.number, child.number)) is True
+        )
         host = replace(self, pair=(child, parent))
         result = Backlog(host).edge(action, child, parent, "parent", True)
         if result.status == "completed":
@@ -134,7 +156,8 @@ class IssueHost:
             expected, body, p = self._link_request()
             require(key.startswith("edge:") and path == expected and data == body)
             require(
-                self.route.read(("dev-parent", parent.number, child.number)) is True
+                self.route.read(("link-plan-entry", parent.number, child.number))
+                is True
             )
             require(not Backlog(self)._relation(child.number, p, "parent"))
             return ["unlinked", p["id"], body]
diff --git a/packages/aitm-github/tests/test_configured.py b/packages/aitm-github/tests/test_configured.py
index bef33d991..21db1aca9 100644
--- a/packages/aitm-github/tests/test_configured.py
+++ b/packages/aitm-github/tests/test_configured.py
@@ -460,7 +460,8 @@ def test_two_roles_never_fall_back():
     assert Board(Route(d, op, "publish", "primary"), 101, "I").join() == "item"
 
 
-def test_child_issuance_and_link():
+@pytest.mark.parametrize("revoke", [None, "issue", "link"])
+def test_child_issuance_and_link(revoke):
     d = destination()
     op = Fake(d)
     route = Route(d, op, "prepare", "bot")
@@ -480,12 +481,12 @@ def test_child_issuance_and_link():
         }
     )
     old = op.get
-    dev = False
+    allowed = set()
     parent = op.rows[0] | dict(number=478, id=478, state="open")
 
     def get(r):
-        if r[0] == "dev-parent":
-            return dev
+        if r[0] in ("issue-plan-entry", "link-plan-entry"):
+            return r in allowed
         if r[0] == "GET":
             if r[1].endswith("/478"):
                 return parent
@@ -500,11 +501,35 @@ def test_child_issuance_and_link():
     with pytest.raises(Hold):
         provider.dispatch(request, claim)
     assert not op.writes
-    dev = True
+    allowed.add(("issue-plan-entry", 478, "first", "d" * 64, "a" * 64, "b" * 64))
+    consume = op.consume
+
+    def withdraw(key, fingerprint):
+        allowed.clear()
+        return consume(key, fingerprint)
+
+    if revoke == "issue":
+        op.consume = withdraw
+        assert provider.dispatch(request, claim).status == "uncertain"
+        assert op.claims and not op.writes
+        return
     child = provider.dispatch(request, claim).issue
     assert child.number == 101
     op.rows[-1]["state"] = "open"
     action = ActionKey(operation_id="prepare", action_id="link")
+    with pytest.raises(Hold):
+        host.link(action, child, IssueRef(issuer=issuer, number=478))
+    assert len(op.writes) == 1
+    allowed.clear()
+    allowed.add(("link-plan-entry", 478, 101))
+    if revoke == "link":
+        op.consume = withdraw
+        assert (
+            host.link(action, child, IssueRef(issuer=issuer, number=478)).status
+            == "unsupported"
+        )
+        assert len(op.claims) == 2 and len(op.writes) == 1
+        return
     for _ in range(2):
         assert (
             host.link(action, child, IssueRef(issuer=issuer, number=478)).status
Context for the exact candidate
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
        raw = call.blobs.get(path)
        if not raw:
            return GuardDecision(
                "unavailable", "child-evidence-unavailable", str(number)
            )
        child = _child(raw, number)
        graduation = child.life.graduation
        parent, _, key = graduation.source_id.partition(":")
        if (
            parent != str(epic.story_id)
            or key not in entries
            or key in children
            or graduation.source_kind != "plan-entry"
            or graduation.parent != epic.story_id
            or child.life.relationships.parent != epic.story_id
            or graduation.source_digest != entries[key].digest
            or child.life.kind != entries[key].kind
        ):
            return GuardDecision("blocked", "stale-child-scope", str(number))
        children[key] = child
        reads.append(ReadExpectation(path=path, digest=sha256(raw).hexdigest()))
    if children.keys() != entries.keys():
    def read(self, request):
        try:
            return self._read(request)
        except Exception:
            raise Hold("independent observation unavailable") from None

    def _read(self, request):
        self.active()
        d = self.destination
        nonce = token_hex(16)
        pin = digest([asdict(d), self.operation, d.reader, request, nonce])
        value, signature = self.operator.observe(d, self.operation, request, nonce)
        require(
            text(signature)
            and self.operator.verify("read", digest(["read", pin, value]), signature)
            is True
        )
        self.active()
        return value

    def check(self):
    def _send(self, key, prior, method, path, body, refresh, *, exclusive=False):
        effect, validate = self._prepare(
            key, prior, method, path, body, exclusive=exclusive
        )
        op = self.operator
        require(digest(refresh()) == effect.prior)
        require(op.consume(effect.key, effect.fingerprint))
        self.check()
        require(
            op.lookup(effect.key) == effect.fingerprint
            and digest(refresh()) == effect.prior
        )
        validate()
        require(digest([method, path, body]) == effect.request)
        try:
            op.exchange(self.actor, method, path, body)
        except Exception:
            raise TimeoutError("claimed GitHub mutation requires observation") from None
"""Explicit initial workflow for a fresh installation only."""

WORKFLOW = """schema = "aitm.workflow/v1"
id = "delivery"
contract = "core.hosted-delivery/v1"

[lifecycle]
terminal = "done"
non_delivery = "done"
reopen_design = "backlog"
reopen_plan = "plan"

[recovery]
design_rework = "backlog"
implementation_rework = "dev"
trip = "plan"
scope_pivot = "plan"

[[states]]
id = "backlog"
label = "Backlog"
onEnter = ["core.story.identity-recorded"]
action = []
onExit = ["core.story.description-complete"]

[[states]]
id = "refine"
label = "Refine"
onEnter = ["core.design.accepted-current"]
action = []
onExit = ["core.refine.complete"]

[[states]]
id = "ready-for-plan"
label = "Ready for Plan"
onEnter = ["core.refine.complete"]
action = []
onExit = ["core.plan.admission-ready"]

[[states]]
id = "plan"
label = "Plan"
onEnter = ["core.plan.admission-ready"]
action = []
childReadyState = "ready-for-plan"
onExit = ["core.epic.children-ready", "core.plan.pickup-basis-current"]

[[states]]
id = "dev"
label = "Dev"
onEnter = ["core.dev.binding-ready"]
action = []
onExit = ["core.dev.deliverable-registered"]

[[states]]
id = "test"
label = "Test"
onEnter = []
action = []
onExit = []

[[states]]
id = "review"
label = "Review"
onEnter = ["core.dev.review-candidate-current"]
action = []
onExit = ["core.closeout.complete"]

[[states]]
id = "done"
label = "Done"
onEnter = ["core.closeout.terminal-disposition-valid", "core.closeout.verify-merged-revision", "core.closeout.update-linked-pr", "core.closeout.verify-size", "core.closeout.verify-estimate", "core.closeout.update-actual", "core.closeout.update-actual-coverage", "core.closeout.update-disposition", "core.closeout.verify-agent-cost", "core.closeout.update-cost", "core.closeout.update-blocked", "core.closeout.verify-retrospective", "core.closeout.verify-signoff", "core.closeout.verify-child-housekeeping", "core.closeout.verify-readback"]
action = ["core.backlog.project"]
onExit = []

[[edges]]
from = "plan"
to = "dev"
prepare = ["core.dev.prepare-binding"]
operation = "core.attempt.begin-or-resume"

[[edges]]
from = "review"
to = "dev"
kind = "rework"
guards = ["core.review.rework-authorized"]
operation = "core.attempt.resume-for-rework"

[[edges]]
from = "review"
to = "done"
operation = "core.story.finalize-delivery"
"""
{"parents":["c3288a95b1e71486e81db00209133bdb75594a8c","8090be0cf8f7bb553f6a2d06302cf2c13e641915"],"sha":"1e4c0a38b9c81b2ea960bf1642952544843dfd11","tree":"dadf31b514b76a83427d48d7508784dc1ddf1c98"}
[{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160482501720","name":"Core Python","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335621/job/160479051977","name":"aitm-ci","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335621/job/160478978678","name":"collect-evidence","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335807/job/160478759647","name":"Integration cap and #1045 coverage floor","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335807/job/160478762365","name":"Refresh GitHub Pages","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335807/job/160478761289","name":"Build and archive the HTML coverage report","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478738616","name":"Core wheel / Core wheel qualification","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478276504","name":"Core tests (git-1)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478276483","name":"Core tests (git-2)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478276522","name":"Core tests (unit)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478276462","name":"Core tests (git-3)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478276485","name":"Core tests (git-4)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478276419","name":"Core Linux containment","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478201011","name":"Core wheel / Core installed wheel (linux)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478142556","name":"Core test plan","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335783/job/160478142921","name":"Core wheel / Core wheel artifact","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335614/job/160478096502","name":"Publish verified Core release","state":"SKIPPED","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335807/job/160478009973","name":"Measure core coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335555/job/160478008849","name":"Core release checker fixtures","state":"SUCCESS","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335621/job/160478009901","name":"python-base","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335807/job/160478009911","name":"Collect full test inventory (linux)","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335621/job/160478009976","name":"file-checks","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335621/job/160478009660","name":"python","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335614/job/160478009577","name":"Core release candidate","state":"SUCCESS","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335621/job/160478009971","name":"quality","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335807/job/160478009866","name":"Measure usage coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335550/job/160478008831","name":"agent-cost","state":"SUCCESS","workflow":"Private Agent Cost"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335807/job/160478009656","name":"Measure tooling coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335618/job/160478009303","name":"viewer","state":"SUCCESS","workflow":"Private viewer"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335552/job/160478009346","name":"history","state":"SUCCESS","workflow":"Private history"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335553/job/160478009135","name":"tia","state":"SUCCESS","workflow":"Private TIA"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335608/job/160478009193","name":"github-provider","state":"SUCCESS","workflow":"Private GitHub provider"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335555/job/160478010346","name":"Core hosted published-wheel qualification","state":"SKIPPED","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51905335555/job/160478009969","name":"Core released wheel (${{ matrix.host }})","state":"SKIPPED","workflow":"Verify published Core"}]
END-1463-8090be0cf8f7bb553f6a2d06302cf2c13e641915
