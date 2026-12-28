---
{
  "blocked-by": [
    238,
    241
  ],
  "blocking": [
    490
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/2026-12-10-ep20-clock.json",
    "draft.md",
    "plan/2026-12-10-c106-admission-plan.md",
    "plan/pr-1128-core.json",
    "plan/pr-1128-coverage.json",
    "plan/pr-1128-final-composition.json",
    "plan/pr-1128-first-coverage-admission.json",
    "plan/pr-1128-local-core-floor.json",
    "plan/pr-1128-reviewed-verifier.json",
    "plan/pr-1128-supplement-composition.json",
    "plan/pr-1128-verifier.json",
    "plan/reviews/pr-1128-source-supplement.json",
    "plan/reviews/pr-1128-source-supplement.md",
    "retro/ep20-closed-readback.json",
    "retro/ep20-verified-delivery.json",
    "retro/ep20-verified-delivery.md"
  ],
  "id": 512,
  "issue": "https://github.com/kburson/aitm/issues/512",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/512/events.jsonl#L1",
  "parent": 489,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C106] Integrate governed PR decisions on trunk",
  "trips": []
}
---

# [Core C106] Integrate governed PR decisions on trunk

[Issue](https://github.com/kburson/aitm/issues/512)

**GitHub issue:** [#512](https://github.com/kburson/aitm/issues/512)

## Current scope and parent

Parent: #489. Core coordination: #2.

Integration owner for governed PR decisions. Run exact-candidate equivalence, push/merge authorization, composed-source and retirement proofs against the combined tree. Review and land the slice on trunk.

**Integration owner.** Prepare the authorized slice resource if applicable. Require exact sibling deliveries #238, #239, #511, #241, slice proof, and the applicable trunk gates before landing. The sibling-delivery set gates merge and is separate from native code prerequisites.

**Estimate:** 2 implementation agent-hours including verification and review. **Blocked by:** #238, #241.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **50** · **P1/S** · **2 agent-hours**. Design accepted for this manual workflow through issue #489 with scope entry **C106**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[PR #1128](https://github.com/kburson/aitm/pull/1128) landed on trunk as `c150d8fec1fb40462ec78d5decb7485e1597e87f` with the reviewed tree `49623d76b819c7b68da6a97a9e997293b8225f29`. All 278 selected Core qualification nodes passed on the trusted merge candidate. The hosted gate measured 543/9,315 integration cases (5.83%) and passed the protected-file coverage checks. [Integration and coverage gate](https://github.com/kburson/aitm/actions/runs/48498421838/job/148987515070) · [Trunk push CI](https://github.com/kburson/aitm/actions/runs/48500741681)

The four sibling landings precede four scoped Core unit test commits. The local exact-source run passed 4,143 unit tests. The hosted proof also covers the governed push and merge grants, exact candidate equivalence, composed Review source and safe retirement. [Reviewed verifier](plan/pr-1128-reviewed-verifier.json) · [Independent source acceptance](plan/reviews/pr-1128-source-supplement.md) · [Hosted Core qualifications](plan/pr-1128-core.json)

## Actual clock time

**Partial Actual of 313.612 agent-seconds (0.08711444 hours).** The measured intervals cover the three isolated qualification workstreams. Mixed coordination, review duration, and hosted runtime are outside measured Actual. [Timing evidence](attachments/timing/2026-12-10-ep20-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | ---: | --- |
| Core lifecycle and evidence | 3,743,616 | 28,498 | 6,301 | Unknown | Unknown |
| Core review activation | 4,766,464 | 13,260 | 3,887 | Unknown | Unknown |
| Core verification guards | 4,302,848 | 262,535 | 4,808 | Unknown | Unknown |
| Grok 4.7 independent source acceptance | 1,876,096 | 93,502 | 10,121 | $0.40316452 | Unknown |
| Shared integration and closeout work | Unknown | Unknown | Unknown | Unknown | Unknown |

Token columns reflect the available agent records. Provider reports cover identified sessions. Verified billed amounts are unknown.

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

