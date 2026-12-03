---
schema: "aitm.story/v0"
id: 818
title: "[External adapters F09 legacy read follow-up] Route legacy Usage export input through selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/818"
parent: 642
children: []
blocking: [695]
blocked-by: [780]
created: "2026-12-03T12:19:06Z"
updated: "2026-12-03T12:46:40Z"
estimate: {"agent-hours": 1.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route legacy Usage export input through selected filesystem

Part of #642 and required for #695. Depends on #780. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route the approved legacy export manifest and Usage payload reads through a selected exact-byte filesystem. Preserve byte and error handling, side effects, shape checks and digest validation. Reuse native byte custody evidence with fake-backed export policy.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T12:50:55Z` and the exact landed tree.
