---
{
  "blocked-by": [
    15,
    48,
    81,
    497,
    505,
    508
  ],
  "blocking": [],
  "children": [
    238,
    239,
    241,
    511,
    512
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/2026-12-10-ep20-clock.json",
    "draft.md",
    "plan/2026-12-09-delivery.md",
    "plan/2026-12-09-integration-reservation.json",
    "plan/2026-12-09-reservation-core.json",
    "plan/2026-12-09-reservation-verifier.json",
    "plan/2026-12-09-upstream.json",
    "retro/ep20-closed-readback.json",
    "retro/ep20-verified-delivery.json",
    "retro/ep20-verified-delivery.md"
  ],
  "id": 489,
  "issue": "https://github.com/kburson/aitm/issues/489",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/489/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Governed PR delivery decisions",
  "trips": []
}
---

# [Epic] Core — Governed PR delivery decisions

[Issue](https://github.com/kburson/aitm/issues/489)

**GitHub issue:** [#489](https://github.com/kburson/aitm/issues/489)

## Scope

Qualify exact push/CI/merge admission, same-target equivalence, composed source and safe retirement with broker fixtures.

Parent: #1. Core coordination: #2.

## Delivery

Integration owner: #512. Require verified sibling deliveries #238, #239, #511, #241, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #48, #81, #497, #505, #508.

## Children

- #238 · C85 · 4 h
- #239 · C86 · 4 h
- #511 · C99 · 4 h
- #241 · C88 · 4 h
- #512 · C106 · 2 h

Estimate: **18 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **200** · **P1/Feature** · **18 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP20**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[PR #1128](https://github.com/kburson/aitm/pull/1128) landed on trunk as `c150d8fec1fb40462ec78d5decb7485e1597e87f` with the reviewed tree `49623d76b819c7b68da6a97a9e997293b8225f29`. All 278 selected Core qualification nodes passed on the trusted merge candidate. The hosted gate measured 543/9,315 integration cases (5.83%) and passed the protected-file coverage checks. [Integration and coverage gate](https://github.com/kburson/aitm/actions/runs/48498421838/job/148987515070) · [Trunk push CI](https://github.com/kburson/aitm/actions/runs/48500741681)

#511, #238, #239 and #241 retained their individually reviewed landings. #512 qualified the composed candidate for trunk. [Composition and receipts](../../005/512/plan/pr-1128-supplement-composition.json)

## Actual clock time

**Partial Actual of 5,723.649 agent-seconds (1.58990250 hours).** Each child’s measured delivery contribution appears once. Shared coordination and unattested time are outside measured Actual. [Timing evidence](attachments/timing/2026-12-10-ep20-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | ---: | --- |
| [#511 attributed work](../../005/511/retro/2026-12-10-511-agent-cost.md) | 10,489,856 | 545,414 | 73,431 | Partial | Unknown |
| [#238 attributed work](../../002/238/retro/2026-12-10-238-delivery-retro.md) | 12,190,592 | 458,862 | 75,113 | Partial | Unknown |
| [#239 attributed work](../../002/239/retro/2026-12-10-239-delivery-retro.md) | 30,398,592 | 616,799 | 88,546 | Partial | Unknown |
| [#241 attributed work](../../002/241/retro/2026-12-10-241-agent-cost.md) | 46,941,824 | 1,199,336 | 145,716 | Partial | Unknown |
| [#512 attributed work](../../005/512/retro/ep20-verified-delivery.md) | 14,689,024 | 397,795 | 25,117 | Partial | Unknown |
| Shared epic coordination | Unknown | Unknown | Unknown | Unknown | Unknown |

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

