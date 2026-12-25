---
schema: "aitm.story/v0"
id: 488
title: "[Epic] Core — Concurrency and recovery qualification"
kind: "epic"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1123"
issue: "https://github.com/kburson/aitm/issues/488"
parent: 1
children: [59, 60, 61, 62]
blocking: []
blocked-by: [31, 48, 58, 66, 81, 500, 502, 504, 505]
created: "2026-11-27T04:48:55Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 13.0, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP19"}
files: {"draft":"draft.md","events":"events.jsonl","design":[],"plan":["plan/2026-12-09-delivery.md","plan/2026-12-09-ep19-disposition.md","plan/2026-12-09-integration-reservation.json","plan/2026-12-09-reservation-verifier.json","plan/2026-12-09-upstream.json","plan/ep19-trunk-admission.md","plan/pr-1123-composition.json","plan/pr-1123-core-final.json","plan/pr-1123-qualified-nodes.json","plan/pr-1123-reviewed-verifier.json","plan/pr-1126-composed-core-nodes.json","plan/pr-1126-composed-source-acceptance.md","plan/reviews/pr-1123-source-final.json","plan/reviews/pr-1123-source-final.md"],"attachments":["attachments/timing/2026-12-09-ep19-clock.json"]}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP19","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
rank: 200
---

# [Epic] Core — Concurrency and recovery qualification

**GitHub issue:** [#488](https://github.com/kburson/aitm/issues/488)

## Scope

Use shared fixtures to prove ordered stops, delivery and store races with the real Core dispatchers.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #62. Require verified sibling deliveries #61, #59, #60, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #31, #48, #58, #66, #81, #500, #502, #504, #505.

## Children

- #61 · C65 · 3.5 h
- #62 · C66 · 3.5 h
- #59 · C70 · 3 h
- #60 · C50 · 3 h

Estimate: **13 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **190** · **P1/Feature** · **13 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP19**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## EP19 delivery

[PR #1123](https://github.com/kburson/aitm/pull/1123) landed on trunk at `a3ac6c8a9e201c5f19146722065cc395f891429f`. All four children are Closed Completed and Done. The exact composed tree passed all 15 qualification cases, hosted CI, the integration cap and coverage floor, trusted verification and independent source review. [Trunk push CI](https://github.com/kburson/aitm/actions/runs/48474642170) · [Delivery sign-off](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/488/retro/ep19-verified-delivery.md)

The recurring C50 regression deterministically verifies disjoint replay after a rejected lease. The 400-sync workload is explicitly selected once for release qualification under #72. [Benchmark and evidence requirements](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/60/plan/c50-regression-and-release-benchmark.md)

## Actual clock time

| Child | Linked PR | Measured active agent seconds |
| --- | --- | ---: |
| #59 | [#1124](https://github.com/kburson/aitm/pull/1124) | 1888.375 |
| #60 | [#1125](https://github.com/kburson/aitm/pull/1125) | 2546.471 |
| #61 | [#1127](https://github.com/kburson/aitm/pull/1127) | 3108.720 |
| #62 | [#1126](https://github.com/kburson/aitm/pull/1126) | 3428.743 |

Measured time covers completed agent work and tool-response waits counted once. Shared or unallocated coordination is outside these totals, so coverage is Partial. [Clock evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/488/attachments/timing/2026-12-09-ep19-clock.json)

## Agent Cost

| Agent | Cached input tokens | New input tokens | Output tokens | Billed cost |
| --- | ---: | ---: | ---: | --- |
| Codex implementer | 51,674,240 | 1,003,474 | 98,789 | Unknown |
| Grok independent review | 13,776,512 | 2,134,000 | 235,937 | Unknown |
| Shared coordination | Unknown | Unknown | Unknown | Unknown |
