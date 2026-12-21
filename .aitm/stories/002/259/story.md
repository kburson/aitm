---
schema: "aitm.story/v0"
id: 259
title: "[M6 V12] Qualify priced Cost replay and board-to-view parity"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/259"
parent: 1380
children: []
blocking: [260]
blocked-by: [230, 252, 258, 257, 1383, 1386, 1387]
created: "2026-11-12T00:33:03Z"
updated: "2026-12-21T07:22:12Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
rank: 65
---

# [M6 V12] Qualify priced Cost replay and board-to-view parity

Parent #1380 · Rank 65 within parent · 3.5 estimated agent-hours · P2

Direct prerequisites — #230, #252, #258, #1383, #1386, #1387, #257. Parent admission also applies.

Confirm the #230 pricing path and retain the verified #257 timing baseline.

## Acceptance criteria

- [ ] Verify the pinned pricing report, rate basis, cutoff, scope and independent usage watermark against the same approved viewer and board publication.
- [ ] Prove verified priced subtotal with Partial coverage in the viewer, held board projection for incomplete price, replay, later usage refresh, and no effect on timing.
- [ ] Retain real-data authorized readback and provenance without raw provider evidence in the hosted bundle.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Cost parity after #522

Use #1199 accounting rules, #1206 provider receipts and #1208–#1210 reporting evidence for the selected M6 path. Keep the original privacy restrictions and existing prerequisites. Recheck the preliminary estimate at pickup.

- [ ] Reconcile unique invocations per actor, assignment and attempt. Compare direct, shared and inclusive subtotals. Count shared reviews once, genuine retries separately and duplicate exports once. A shared PR gives no basis for equal child allocations.
- [ ] Compare cached input, new input, output, provider duration and coverage against independent receipts. Separate currency, rate version, API estimate, provider amount and verified bill. Never derive dollar cost from elapsed hours or token counts without a valid rate basis.
- [ ] Replay missing Codex quantities alongside known reviewer usage as in #522. Show a partial subtotal with a reason and hold the unsupported total. Distinguish unknown from evidenced zero. Exercise a late price correction without changing timing, effort or the frozen prior report.
- [ ] Retain sanitized comparison evidence across pinned source, board and viewer. Confirm private IDs and raw provider material are absent. Local fixtures leave separately authorized hosted parity pending.

## #1199 controlled fixture handoff

Replay the [usage and price cases](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/qualification.md#controls-and-fixture-handoff) with the [pinned worksheet tests](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-core/tests/unit/test_metrics_qualification.py), [controlled board mapping](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1208/plan/projection.md) and [private viewer demo](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-viewer/README.md#private-metrics-v2). Check that direct and inclusive amounts for the same receipt count once. The mismatched cutoff leaves Cost blank. Include an equal-cutoff positive billed example at hosted verification. These controls leave live qualification and hosted parity pending.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)
