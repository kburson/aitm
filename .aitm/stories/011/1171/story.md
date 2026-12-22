---
schema: "aitm.story/v0"
id: 1171
title: "[Epic] Hosted Viewer and dependency maps"
kind: epic
state: "done"
issue: https://github.com/kburson/aitm/issues/1171
parent: 1
rank: 345
children: [258, 1382, 1383, 1241]
blocking: [1380, 1381, 1388]
blocked-by: []
created: "2026-12-14T04:11:08Z"
updated: "2026-12-22T04:15:12Z"
last-branch: planning
estimate: {"agent-hours": 14, "size": "Epic", "scope": "sum including synthetic baseline"}
priority: "P3"
origin: ".aitm/stories/002/247/plan/2026-12-13-local/README.md"
files: {"events": "events.jsonl", "design": [], "plan": ["plan/delivery.md"], "attachments": []}
expansions: []
trips: []
---

# [Epic] Hosted Viewer and dependency maps

Parent #1 · Rank 345 within parent · 14 estimated agent-hours · P3

Direct prerequisites — None. Parent admission also applies.

## Scope and acceptance

Keep the epic open in Dev because implementation has landed. Preserve original events, PRs and estimates. Record current administrative reconciliation only. No invented historical phases, clocks, grants or replacement for the epic. Close after all four children are signed off and the same current, authorized hosted release and local fallback pass combined readback. Metrics and distribution move intact to #1380 and #1381.

## Delivery order

- #258 · [M6 V10] Deliver synthetic GitHub Pages hosting and scoped issue links · Rank 50 · 3.5h
- #1382 · Publish the approved real Viewer snapshot · Rank 52 · 4h
- #1383 · Qualify hosted refresh and recovery · Rank 55 · 3.5h
- #1241 · [Viewer] Qualify hosted dependency maps after local delivery and route approval · Rank 140.8 · 3h

Retain the synthetic deployment as the delivered baseline. Require independent acceptance for the changed snapshot, recovery and hosted graph. No live metrics or distribution work here.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)


[Independent review and issue bindings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/reviews/2026-12-21-viewer-delivery.md)

## Combined acceptance

Fresh installed fallback and hosted readback passed. Reviewing delivery evidence for all four children before closure.

## Delivered

[Signed epic acceptance](retro/acceptance.md) · All four children Done and Delivered. Hosted and local readback passed on the same approved release. Closed completed at rank 345. Numeric Actual and Cost remain unknown.

## Agent Cost

Partial coverage. The four child rows roll up the original provider receipts once. Individual turns are in the linked child records. Codex usage, billable cost and actual engagement are unknown. No elapsed-time substitution or additional charge for the product restructuring review.

| Activity | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex epic verification | Unknown | Unknown | Unknown | Unknown | Unknown |
| #258 · 7 review records | 59520 | 136637 | 79367 | 0.26494024 | Unknown |
| #1382 · 15 review records | 68096 | 270582 | 94975 | 0.38932108 | Unknown |
| #1383 · 14 review records | 71552 | 259947 | 112277 | 0.41797288 | Unknown |
| #1241 · 19 review records | 132352 | 375193 | 174448 | 0.63350500 | Unknown |
| Known review subtotal | 331520 | 1042359 | 461067 | 1.70573920 | Unknown |
