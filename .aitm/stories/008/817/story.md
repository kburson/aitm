---
schema: "aitm.story/v0"
id: 817
title: "[External adapters F01 binding read follow-up] Route Core binding lookup and entity enumeration through selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/817"
parent: 642
children: []
blocking: [695]
blocked-by: [763]
created: "2026-12-03T12:19:05Z"
updated: "2026-12-03T12:51:05Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Core binding lookup and entity enumeration through selected filesystem

Part of #642 and required for #695. Depends on #763. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route Workspace lookup and entity enumeration through the existing selected filesystem. Preserve missing, mismatch, active entity and exact proof handling. Keep native confined file coverage and add a fake-backed regression for selection.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T12:54:28Z` and the exact landed tree.
