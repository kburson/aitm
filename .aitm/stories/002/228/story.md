---
{
  "blocked-by": [
    23,
    53,
    54,
    55,
    56,
    72
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/2026-12-13-private-qualification.md"
  ],
  "id": 228,
  "issue": "https://github.com/kburson/aitm/issues/228",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/2026-11-11-181-slice-c-implementation-plan.md",
  "parent": 2,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Qualify legacy dashboard timing replay",
  "trips": []
}
---

# [Core] Qualify legacy dashboard timing replay

[Issue](https://github.com/kburson/aitm/issues/228)

[GitHub issue #228](https://github.com/kburson/aitm/issues/228) · [Owner epic #2](https://github.com/kburson/aitm/issues/2)

## Current refinement

**Refine**, **Rank 10 within #2**, size **S**, estimate **3.75 agent-hours**. Qualify legacy dashboard timing replay against the released Core and pinned #181/#111 inputs. The existing 3.75 h transfer estimate covers evidence setup, scoped replay and failure cases, and verification of the result. The required release qualification in #72 remains an implementation prerequisite. [Sizing basis](../../000/2/2026-11-26-coordination-and-follow-up-refinement.md).

## Scope

This carries forward C02 from the owner-approved #181 scope transfer to #2. The 3.75 h estimate is preliminary and subject to refinement and JIT. #181's local delivery closes independently.

## Acceptance criteria

- [x] Replay the frozen #181 and #111 timing evidence through the supported Core adoption and pinned reader on a disposable clone. Preserve stable identity, source digests, scoped qualified intervals, historical totals and Partial or Unknown coverage. Timing can qualify with usage absent.
- [x] Exercise identical replay, proven splits, reattribution and interrupted publication. Hold conflicts and incomplete publication. Verify fresh-clone/index equality and preserve previous published views.
- [x] Production adoption requires the applicable released Core and an authorized cutover. Private qualification approved for this story.

## Evidence and prerequisites

- [Reviewed Slice C section](https://github.com/kburson/aitm/blob/20ae85e8e38fd3417e1ec0acd6e4e9f99b5cb22b/.aitm/stories/001/181/plan/2026-11-11-181-slice-c-implementation-plan.md#c02-adopt-legacy-receipts-through-core) and [completed C01 evidence](https://github.com/kburson/aitm/blob/c794b1b0be8b7bb67ba7bb1d530fe8a80296f95b/.aitm/stories/002/227/attachments/qualification.md).
- Runtime prerequisites #23, #53, #54, #55, #56, #72. Preserve the release, scope and authority gates in the reviewed section.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **3.75 agent-hours**. Design accepted for this manual workflow through issue #2 with scope entry **#228**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md). Admission to Planning waits for #72 and the remaining upstream prerequisites.

## December 13 readiness review

Planning. [Private qualification results, outstanding acceptance checks and #247 handoff](../../000/2/plan/2026-12-13-readiness/README.md). Public distribution remains deferred.

## Private qualification complete

[Sign-off, scope and Agent Cost](retro/2026-12-13-private-qualification.md) · [Linked PR #1165](https://github.com/kburson/aitm/pull/1165). This decision supersedes earlier scheduling holds for this issue. Public distribution remains deferred.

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
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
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
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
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
{}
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

