---
schema: "aitm.story/v0"
id: 52
title: "[Core C45] Spike deliverable binding and validation walk"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1093"
issue: "https://github.com/kburson/aitm/issues/52"
parent: 487
children: []
blocking: [57, 65, 1089]
blocked-by: [21, 30, 38, 42, 45, 46, 49, 1082, 1083, 1084, 1085]
created: "2026-11-09T08:03:07Z"
updated: "2026-12-09T08:13:03Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/core-implementation-plan.md#c45-spike-deliverable-binding-and-validation-walk"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-c45-prerequisite-assessment.md", "plan/2026-12-08-c45-installed-probe.txt", "plan/2026-12-08-c45-deliverable.md", "plan/2026-12-08-c45-deliverable-jit.json", "plan/reviews/2026-12-08-c45-deliverable-jit.md", "plan/2026-12-08-pr-1093-candidate.json", "plan/reviews/2026-12-09-pr-1093-ci-round-1.json", "plan/reviews/2026-12-09-pr-1093-ci-disposition.md", "plan/2026-12-08-pr-1093-replacement-candidate.json", "plan/2026-12-08-pr-1093-replacement-local.json", "plan/reviews/2026-12-09-pr-1093-replacement-native.md", "plan/reviews/2026-12-09-pr-1093-replacement-native.json", "plan/reviews/2026-12-09-pr-1093-replacement-ci-attempt-1.json", "plan/2026-12-08-pr-1093-hosted.json", "plan/2026-12-08-pr-1093-verifier-review.json", "plan/reviews/2026-12-08-pr-1093-source-round-1.md", "plan/reviews/2026-12-08-pr-1093-source-round-1-receipt.json", "plan/reviews/2026-12-09-pr-1093-source-replacement-native.md", "plan/reviews/2026-12-09-pr-1093-source-replacement-native.json", "plan/reviews/2026-12-08-pr-1093-round-1-disposition.md"], "attachments": []}
expansions: []
trips: []
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "C45", "parent": 487}
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":487,"design_sources":[2],"scope_entry":"C45","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Core C45] Spike deliverable binding and validation walk

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#487](https://github.com/kburson/aitm/issues/487). Key: C45. Estimate: **3 h**. Blocked by: #21, #30, #38, #42, #45, #46, #49.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#52](https://github.com/kburson/aitm/issues/52) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C45 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is the 3 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c45-spike-deliverable-binding-and-validation-walk), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C29 / #38](../38/story.md), [C33 / #30](../30/story.md), [C35 / #42](../42/story.md), [C38 / #45](../45/story.md), [C39 / #46](../46/story.md), [C42 / #49](../49/story.md), [C16 / #21](../21/story.md).

**Blocking:** [C61 / #57](../57/story.md), [C49 / #65](../65/story.md).

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 3 h · **Depends on:** C29, C33, C35, C38, C39, C42, C16 · **Parent:** #2 · **Priority/size:** P1/S.

**Mandatory shared-file predecessors:** C16. These are included in Depends on and must be carried into the leaf issue graph.

**Touched files:** src/aitm_core/deliverables.py; src/aitm_core/cli/deliverables.py; src/aitm_core/cli/bind.py; packages/aitm-core/tests/integration/test_c45.py.

**Consumes:** delivered contracts from the listed dependencies (or no core prerequisite for C01). **Produces:** `register_deliverable(binding, path) -> DeliverableRef; validate_deliverable(ref, checks) -> ValidationReceipt`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_spike_cli_walk: real bind --deliverable, research/input JIT, deliverable add/validate, effective independent review, exact archival delivery and signoff operate without story implementation commits. Executable checks use C34 preparation and C32 admission through C35 selected lane. Changed bytes invalidate proof and stale binding cannot certify replacement.
- [ ] **Implement:** the named contract and its owned adapter within the stated paths; preserve every global constraint and failure distinction.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_c45.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** C16 owns generic binding purpose/capability validation; C45 wires deliverable registration/adapter and tests it. No arbitrary deliverable pass flag.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: C16 owns generic binding purpose/capability validation; C45 wires deliverable registration/adapter and tests it. No arbitrary deliverable pass flag.

Pin current source and prerequisite delivery evidence before Develop. Keep the common plan verification/review/delivery cycle and exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:03:07Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `c8cef512e34c5c9ba1be8178a138269adebdcc62ea6915ff8d2d5a0b0dfd36af`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C45",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "c8cef512e34c5c9ba1be8178a138269adebdcc62ea6915ff8d2d5a0b0dfd36af"
}
```

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **3 agent-hours**. Design accepted for this manual workflow through issue #487 with scope entry **C45**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Authorized Spike prerequisite split

[Scope, linkage and delivery order](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md).

## Local lifecycle prerequisites

The delivered Spike slice precedes the local pickup repair because both use the installed lifecycle assembly. [Approved scope and verified graph](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-08-local-lifecycle-prerequisites.md)
