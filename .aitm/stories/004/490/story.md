---
{
  "blocked-by": [
    15,
    66,
    81,
    508,
    512
  ],
  "blocking": [],
  "children": [
    240,
    242,
    513,
    514,
    1136
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/ep21-clock.json",
    "draft.md",
    "plan/2026-12-10-delivery.md",
    "plan/2026-12-10-integration-reservation.json",
    "plan/2026-12-10-phase-prerequisite-native.json",
    "plan/2026-12-10-phase-prerequisite.md",
    "plan/2026-12-10-upstream.json",
    "plan/pr-1133-final-composition.json",
    "plan/pr-1133-final-core.json",
    "plan/pr-1133-final-coverage.json",
    "plan/pr-1133-final-reviewed-verifier.json",
    "plan/pr-1133-final-verifier.json",
    "plan/pr-1133-reservation-core.json",
    "plan/pr-1133-reservation-coverage.json",
    "plan/pr-1133-reservation-verifier.json",
    "plan/reviews/2026-12-10-phase-prerequisite-plan-review.md",
    "plan/reviews/pr-1133-final-source-acceptance.json",
    "plan/reviews/pr-1133-final-source-acceptance.md",
    "retro/ep21-closed-readback.json",
    "retro/ep21-verified-delivery.json",
    "retro/ep21-verified-delivery.md"
  ],
  "id": 490,
  "issue": "https://github.com/kburson/aitm/issues/490",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/490/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Installed hosted delivery composition",
  "trips": []
}
---

# [Epic] Core — Installed hosted delivery composition

[Issue](https://github.com/kburson/aitm/issues/490)

**GitHub issue:** [#490](https://github.com/kburson/aitm/issues/490)

## Scope

Drive configured pickup, rework, delivery and resumed closeout through the same installed CLI/MCP dispatcher.

Parent: #1. Core coordination: #2.

## Delivery

Integration owner: #514. Require verified sibling deliveries #240, #242, #1136, #513, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #66, #81, #508, #512.

## Children

- #240 · C87 · 4 h
- #242 · C89 · 3.5 h
- #1136 · Qualified installed hosted phase ports · 2.5 h
- #513 · C100 · 4 h
- #514 · C101 · 4 h

Current forecast is **18 implementation agent-hours**, including verification and review. The original Refine estimate was **15.5 hours**. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **210** · **P1/Feature** · **15.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP21**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

Signed by the Codex delivery coordinator at `2026-12-10T12:56:16Z`. [PR #1133](https://github.com/kburson/aitm/pull/1133) landed on trunk at `e7fd060643959d3f86a1784ee579731e20e9ddfd` with the independently accepted tree `09eadf597f93d2608f4bc5533755fece820b1042`. All five children have verified Done and Linked PR readbacks. The hosted Core receipt passed 304 selected cases. The coverage gate passed with 548/9,419 integration cases (5.82%). [Trunk push CI](https://github.com/kburson/aitm/actions/runs/48550129827) · [Coverage gate](https://github.com/kburson/aitm/actions/runs/48546974753/job/149154967756) · [Exact composition](plan/pr-1133-final-composition.json) · [Independent source acceptance](plan/reviews/pr-1133-final-source-acceptance.md)

The installed workflow proof runs configured pickup and rework through exact hosted delivery and authored closeout. The installed CLI and MCP fixture use the same versioned Core operation and recover the original retained delivery. The fixture also verifies post-delivery refusal and interrupted closeout replay.

## Actual clock time

**Partial Actual of 8,612.780 agent-seconds (2.39243889 hours).** The measured child intervals appear once. Shared and otherwise unattributed work is excluded. [Timing evidence](attachments/timing/ep21-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | --- | --- |
| [#240 attributable work](../../002/240/retro/ep21-delivery.md) | 33,788,672 | 438,209 | 81,536 | Partial | Unknown |
| [#242 attributable work](../../002/242/retro/ep21-delivery.md) | 24,305,152 | 406,962 | 69,811 | Partial | Unknown |
| [#1136 attributable work](../../011/1136/retro/ep21-delivery.md) | 14,221,312 | 321,061 | 60,349 | Partial | Unknown |
| [#513 attributable work](../../005/513/retro/ep21-delivery.md) | 55,604,992 | 729,951 | 125,909 | Partial | Unknown |
| [#514 attributable work](../../005/514/retro/ep21-delivery.md) | 61,418,496 | 1,556,251 | 215,427 | Partial | Unknown |
| Grok 4.7 EP21 prerequisite plan review | 1,924,864 | 202,384 | 17,249 | $0.50003596 | Unknown |
| Grok 4.7 exact aggregate source acceptance | 2,561,408 | 158,009 | 12,261 | $0.56789792 | Unknown |
| Shared integration and coordination | Unknown | Unknown | Unknown | Unknown | Unknown |

The table records observed usage. Verified billed amounts are unknown.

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

