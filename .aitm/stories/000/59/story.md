---
schema: "aitm.story/v0"
id: 59
title: "[Core C70] Post-preflight consumer integration qualification"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1124"
issue: "https://github.com/kburson/aitm/issues/59"
parent: 488
children: []
blocking: [68, 69]
blocked-by: [36, 37, 39, 40, 58]
created: "2026-11-09T08:03:37Z"
updated: "2026-12-10T02:36:19Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/core-implementation-plan.md#c70-post-preflight-consumer-integration-qualification"
files: {"draft":"draft.md","events":"events.jsonl","design":[],"plan":["plan/2026-12-09-jit-acceptance.json","plan/2026-12-09-jit.md","plan/2026-12-09-pr-1124-core-final.json","plan/2026-12-09-pr-1124-core-plan.json","plan/2026-12-09-pr-1124-core-run.json","plan/2026-12-09-pr-1124-reviewed-verifier.json","plan/2026-12-09-pr-1124-test-verifier.json","plan/reviews/2026-12-09-jit.md","plan/reviews/2026-12-09-pr-1124-source-final.json","plan/reviews/2026-12-09-pr-1124-source-final.md","plan/reviews/2026-12-09-pr-1124-source-response.md","plan/reviews/2026-12-09-pr-1124-source-round-1.json","plan/reviews/2026-12-09-pr-1124-source-round-1.md"],"attachments":["attachments/timing/2026-12-09-59-active-clock.json"]}
expansions: []
trips: []
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "C70", "parent": 488}
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":488,"design_sources":[2],"scope_entry":"C70","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Core C70] Post-preflight consumer integration qualification

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#488](https://github.com/kburson/aitm/issues/488). Key: C70. Estimate: **3 h**. Blocked by: #36, #37, #39, #40, #58.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#59](https://github.com/kburson/aitm/issues/59) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C70 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is the 3 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c70-post-preflight-consumer-integration-qualification), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C31 / #40](../40/story.md), [C64 / #58](../58/story.md), [C27 / #36](../36/story.md), [C28 / #37](../37/story.md), [C30 / #39](../39/story.md).

**Blocking:** [C52 / #68](../68/story.md), [C59 / #69](../69/story.md).

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 3 h · **Depends on:** C31, C64, C27, C28, C30 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** tests/integration/test_preflight_consumers.py.

**Consumes:** actual production AttemptPreflight from C31, delivered consumer behavior and C64 deterministic two-clone fixtures. **Produces:** `qualify_preflight_consumers(fixture: SharedStoreFixture) -> QualificationReport`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_reconcile_with_real_preflight covers C27 positive/refusal behavior; test_provisional_attempt_with_real_preflight covers C28 advisory provisional entry and later acceptance/bind/reconcile retaining attempt/clock/allowance. test_expand_with_real_preflight parametrizes C30 local/shared construction failure, competing-clone candidate retry and lost ACK against actual installed preflight; all final related facts name the winning child and the origin never has an unblocked gap. Reuse C64 barriers and delivered producer input vectors, not a new harness. Include required trip/second-expansion refusal and assert no fixture preflight is installed. These are post-installation consumer proofs in this one owned suite; predecessor suites remain unchanged.
- [ ] **Implement:** compose the named integration proofs over delivered behavior; missing product semantics return to their owning leaf/replan.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_preflight_consumers.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** Three bounded consumer groups reuse C64 and existing producers. No new trip algorithm, allocator, framework or private fixture fork. Gate B stays pending until this post-installation matrix passes; C31/C32 alone establish only the control baseline.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: Three bounded consumer groups reuse C64 and existing producers. No new trip algorithm, allocator, framework or private fixture fork. Gate B stays pending until this post-installation matrix passes; C31/C32 alone establish only the control baseline.

Pin current source and prerequisite delivery evidence before Develop. Keep the common plan verification/review/delivery cycle and exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:03:37Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `7546a42ef8211179f9550a93f7b31317009f6282ea3597cc01d8562055696c25`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C70",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "7546a42ef8211179f9550a93f7b31317009f6282ea3597cc01d8562055696c25"
}
```

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **3 agent-hours**. Design accepted for this manual workflow through issue #488 with scope entry **C70**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Delivery

[PR #1124](https://github.com/kburson/aitm/pull/1124) landed on the EP19 integration branch at `0a5762c6dfaf9d5ffbbd9a28818dc1f0885ec111`. GitHub reports **Closed Completed** and Project 24 reports **Done**. [Verified delivery and sign-off](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/59/retro/2026-12-09-59-delivery.md)

## Actual clock time

Recorded 1888.375 active agent seconds (0.524549 agent-hours) from completed agent turns and independent reviews. Tool-response waits are included once. Shared coordinator time remains unattributed, so coverage is Partial. [Clock evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/59/attachments/timing/2026-12-09-59-active-clock.json)

## Agent Cost

| Agent | Cached input tokens | New input tokens | Output tokens | Billed cost |
| --- | ---: | ---: | ---: | --- |
| Codex implementer | 17,464,448 | 297,791 | 27,404 | Unknown |
| Grok independent review | 2,264,320 | 460,208 | 50,615 | Unknown |
| Shared coordination | Unknown | Unknown | Unknown | Unknown |
