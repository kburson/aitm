---
schema: "aitm.story/v0"
id: 877
title: "[External adapters C04 follow-up] Run Darwin observation only on demand"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/877"
parent: 694
children: []
blocking: [694]
blocked-by: [868, 878]
created: "2026-12-04T03:08:59Z"
updated: "2026-12-04T03:08:59Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Run Darwin observation only on demand

Keep the hosted observer available for explicit qualification. Do not
start it for ordinary Core or workflow changes. Preserve the separate
Linux CI and the observer's manual evidence and budget limits. The
[platform CI inventory](../../006/694/plan/platform-ci-inventory.md)
records the relevant native coverage and trigger recommendation.

The exact approved trunk sweep from #878 is available. The observer runs through an explicit diagnostic-only dispatch on the same sweep.

[Delivery and Agent Cost](retro/delivery.md).
