---
{
  "blocked-by": [
    39,
    40,
    41,
    42,
    45,
    49,
    57,
    58,
    79,
    80
  ],
  "blocking": [
    68,
    69,
    1146
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/2026-12-09-61-active-clock.json",
    "draft.md",
    "plan/2026-12-09-jit-acceptance.json",
    "plan/2026-12-09-jit.md",
    "plan/2026-12-09-pr-1127-base-refresh.md",
    "plan/2026-12-09-pr-1127-core-final.json",
    "plan/2026-12-09-pr-1127-core-refreshed.json",
    "plan/2026-12-09-pr-1127-reviewed-verifier.json",
    "plan/reviews/2026-12-09-jit.md",
    "plan/reviews/2026-12-09-pr-1127-source-final.json",
    "plan/reviews/2026-12-09-pr-1127-source-final.md",
    "plan/reviews/2026-12-09-pr-1127-source-original-base.json",
    "plan/reviews/2026-12-09-pr-1127-source-original-base.md",
    "retro/2026-12-09-61-delivery.json",
    "retro/2026-12-09-61-delivery.md"
  ],
  "id": 61,
  "issue": "https://github.com/kburson/aitm/issues/61",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 488,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C65] Execution fences and clock-rebuild qualification",
  "trips": []
}
---

# [Core C65] Execution fences and clock-rebuild qualification

[Issue](https://github.com/kburson/aitm/issues/61)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#488](https://github.com/kburson/aitm/issues/488). Key: C65. Estimate: **3.5 h**. Blocked by: #39, #40, #41, #42, #45, #49, #57, #58, #79, #80.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#61](https://github.com/kburson/aitm/issues/61) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C65 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is the 3.5 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c65-execution-fences-and-clock-rebuild-qualification), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C64 / #58](../58/story.md), [C30 / #39](../39/story.md), [C31 / #40](../40/story.md), [C32 / #41](../41/story.md), [C35 / #42](../42/story.md), [C38 / #45](../45/story.md), [C42 / #49](../49/story.md), [C61 / #57](../57/story.md), [C76 / #79](../79/story.md), [C79 / #80](../80/story.md).

**Blocking:** [C52 / #68](../68/story.md), [C59 / #69](../69/story.md).

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 3.5 h · **Depends on:** C64, C30, C31, C32, C35, C38, C42, C61, C76, C79 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** tests/integration/test_execution_races.py.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `run_execution_races(fixture: SharedStoreFixture) -> QualificationReport`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** Using C64 and delivered producer cases, collect test_expansion_completion_fence (pending expansion versus actual test/promote/signoff), test_shared_stop_no_test_launch (published enforce stop versus offline test, no subprocess marker), test_trip_before_sync_and_pass (qualifying overrun before sync, CAS retry and completion), and test_reservation_and_review_rebuild (lost identity response resolved without child plus early verdict/later evidence-reconcile activation, discard private caches and rebuild pause/resume/stop from events). Retain workspace/results; no authored import, second launch or effective pass overtakes a stop. Four focused scenarios reuse contract-conforming activity and race hooks; no harness implementation here. Resolve the actual production StoryExitGuards edge evaluators from C76/C79; no fixture evaluator is installed. Before injected failures, establish the applicable positive source/receipt/review/delivery prerequisites through the real pipeline. Assert the specific intended refusal cause (expansion-pending, trip, admission-fenced or stale-generation as appropriate), and reject evaluator-unavailable as a satisfying outcome. This prevents missing composition from making negative assertions pass vacuously.
- [ ] **Implement:** the named qualification/checker contract within these paths; no missing product behavior is hidden here.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_execution_races.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** No fabricated engagement, source-review authority or real provider capability; fixture evidence is explicit.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: No fabricated engagement, source-review authority or real provider capability; fixture evidence is explicit.

Pin current source and prerequisite delivery evidence before Develop. Keep the common plan verification/review/delivery cycle and exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:03:45Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `4f91a91331bfb5fc2e5eada026da96bf619004141fa5da9aca95e1a1ad2ad1f4`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C65",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "8b290dd1d7b9f8adfc111afa6e9ae328469c228c773131ea4b043c37a938e85f"
}
```

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #488 with scope entry **C65**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Delivery

[PR #1127](https://github.com/kburson/aitm/pull/1127) landed on the EP19 integration branch at `5098eac1b17ed30946c9adf4c806cba2dd93e1f6`. GitHub reports **Closed Completed** and Project 24 reports **Done**. [Verified delivery and sign-off](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/61/retro/2026-12-09-61-delivery.md)

## Actual clock time

Recorded 3108.720 active agent seconds (0.863533 agent-hours) from completed agent turns and independent reviews. Tool-response waits are included once. Shared coordinator time remains unattributed, so coverage is Partial. [Clock evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/61/attachments/timing/2026-12-09-61-active-clock.json)

## Agent Cost

| Agent | Cached input tokens | New input tokens | Output tokens | Billed cost |
| --- | ---: | ---: | ---: | --- |
| Codex implementer | 17,541,888 | 309,809 | 30,657 | Unknown |
| Grok independent review | 2,190,080 | 393,480 | 42,198 | Unknown |
| Shared coordination | Unknown | Unknown | Unknown | Unknown |

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{
  "decomposition": {
    "agent_hours": 3.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  }
}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

