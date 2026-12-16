---
schema: "aitm.story/v0"
id: 259
title: "[M6 V12] Qualify priced Cost replay and board-to-view parity"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/259"
parent: 1171
children: []
blocking: [260]
blocked-by: [230, 252, 258]
created: "2026-11-12T00:33:03Z"
updated: "2026-12-16T03:05:34Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V12] Qualify priced Cost replay and board-to-view parity

[GitHub issue #259](https://github.com/kburson/aitm/issues/259) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v12-259)

Proposed implementation estimate **3.5 agent-hours**. Internal predecessors: #252, #258.

Native prerequisites are #252, #258 and live Core Cost receiver qualification #230. #230 uses the delivered #459 producer and Core #51. The M2 Cost field/readback contract and authorized scope remain required.

## Acceptance criteria

- [ ] Verify the pinned pricing report, rate basis, cutoff, scope and independent usage watermark against the same approved viewer and board publication.
- [ ] Prove verified priced subtotal with Partial coverage in the viewer, held board projection for incomplete price, replay, later usage refresh, and no effect on timing.
- [ ] Retain real-data authorized readback and provenance without raw provider evidence in the hosted bundle.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Deferred scope

[Parent #1171](../../011/1171/story.md) supersedes the original parent. Keep private builds. No deployment or public distribution is authorized. #260 is the last, optional decision.

## Cost parity after #522

Use #1199 accounting rules, #1206 provider receipts and #1208–#1210 reporting evidence for the selected M6 path. Keep #1171 restrictions and existing prerequisites. Recheck the preliminary estimate at pickup.

- [ ] Reconcile unique invocations per actor, assignment and attempt. Compare direct, shared and inclusive subtotals. Count shared reviews once, genuine retries separately and duplicate exports once. A shared PR gives no basis for equal child allocations.
- [ ] Compare cached input, new input, output, provider duration and coverage against independent receipts. Separate currency, rate version, API estimate, provider amount and verified bill. Never derive dollar cost from elapsed hours or token counts without a valid rate basis.
- [ ] Replay missing Codex quantities alongside known reviewer usage as in #522. Show a partial subtotal with a reason and hold the unsupported total. Distinguish unknown from evidenced zero. Exercise a late price correction without changing timing, effort or the frozen prior report.
- [ ] Retain sanitized comparison evidence across pinned source, board and viewer. Confirm private IDs and raw provider material are absent. Local fixtures leave separately authorized hosted parity pending.

## #1199 controlled fixture handoff

Replay the [usage and price cases](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/qualification.md#controls-and-fixture-handoff) with the [pinned worksheet tests](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-core/tests/unit/test_metrics_qualification.py), [controlled board mapping](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1208/plan/projection.md) and [private viewer demo](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-viewer/README.md#private-metrics-v2). Check that direct and inclusive amounts for the same receipt count once. The mismatched cutoff leaves Cost blank. Include an equal-cutoff positive billed example at hosted verification. These controls leave live qualification and hosted parity pending.
