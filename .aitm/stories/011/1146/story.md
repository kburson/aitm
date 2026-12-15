---
schema: "aitm.story/v0"
id: 1146
title: "[Core] Reduce installed Core read latency"
kind: "story"
state: "review"
linked-pr: "https://github.com/kburson/aitm/pull/1174"
issue: "https://github.com/kburson/aitm/issues/1146"
parent: null
children: []
blocking: []
blocked-by: [23, 55, 56, 59, 60, 61, 62, 65, 66, 67, 240, 691, 831, 1104]
created: "2026-12-10T13:40:26Z"
updated: "2026-12-15T01:28:28Z"
last-branch: "codex/1146-installed-reads"
estimate: {"agent-hours": 4, "size": "S"}
priority: "P1"
origin: ".aitm/stories/004/491/plan/2026-12-10-performance-replan-draft.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode": "owner-directed-manual-inheritance", "parent": 491, "design_sources": [2], "scope_entry": "EP22/C52-read-path", "evidence": ".aitm/stories/004/491/plan/2026-12-10-performance-replan-draft.md"}
---

# [Core] Reduce installed Core read latency

Originating epic #491. This open follow-up has its own timing design and does not gate Core M1. Historic estimate four implementation agent-hours, P1/S.

Reduce installed read latency while preserving the pinned tree, committed policy, full guard explanation, and failure semantics. The [measured acceptance plan](plan/2026-12-14-delivery.md) supersedes the 135 ms checkpoint. [Independent plan review](plan/2026-12-14-jit-review.md) passed. M1 gates remain unchanged.

[Linked PR #1174](https://github.com/kburson/aitm/pull/1174) · [Test evidence](retro/checks.md)

## Historical evidence

[Historical optimization amendment](../../004/491/plan/2026-12-10-performance-replan-draft.md) · [Pickup draft](../../004/491/plan/2026-12-10-read-path-pickup-draft.md)

The [feasibility checkpoint failed](plan/2026-12-10-feasibility.md). The best installed samples were 369 ms for `show`, 366 ms for `list`, and 554 ms for `explain`. Carry the measured gap into the [EP22 replan](../../004/491/plan/2026-12-10-read-path-replan.md) before Develop.

The [owner-approved broader feasibility run](plan/2026-12-10-broader-feasibility.md) cut native Git starts to six per read. All standalone fresh CLI candidates still exceeded 150 ms. An experimental warmed worker reduced median client wall time but introduced readiness, cold-start, and latency-tail questions. The story remains in Planning.

The [standalone spike and delivery plan](plan/2026-12-10-standalone-delivery-plan.md) records the narrower warm-index path, remaining explanation startup work, and the exact checkpoint for resuming Develop. All disposable spike tests and prototypes were removed. Planning retains measurements and the implementation order.

[Owner decision and Core M1 scope](../../004/491/plan/2026-12-10-approved-measured-read-gate.md)

The [December 14 installed checkpoint](plan/2026-12-14-installed-checkpoint.md) improved median show, list and bound explain by 18.2%, 13.7% and 29.3%. Every sample still exceeded 135 ms. Retain Planning pending a new approach or an explicit change to the standalone acceptance target. [Raw observations](plan/2026-12-14-installed-checkpoint.json).

The [Git timing spike](plan/2026-12-14-git-timing/README.md) measured 11 native scenarios, seven write sizes and four installed read paths on both builds. Trunk median Git wait was 184 ms for show, 188 ms for list, 342 ms for backlog explain and 797 ms for bound explain. Use the [measured subsystem expectations](plan/2026-12-14-git-timing/reads.csv) and [adapter timings](plan/2026-12-14-git-timing/adapters.csv) for investigation on the reference machine. The existing standalone checkpoint and release gates remain unchanged.
