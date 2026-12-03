---
schema: "aitm.story/v0"
id: 831
title: "[External adapters G01 committed policy follow-up] Select typed Git for Core committed policy facts"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/831"
parent: 642
children: []
blocking: [695, 842]
blocked-by: [648]
created: "2026-12-03T12:47:34Z"
updated: "2026-12-03T13:37:28Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select typed Git for Core committed policy facts

Part of #642 and required for #695. Depends on #648. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route committed regular tree entry reads, anchor/ref-format checks, and current direct revision-kind and ancestry observations in Core config through selected typed Git operations. Preserve exact committed bytes and all existing policy outcomes. Keep malformed, symbolic and failed admission decisions fake-backed; reuse the corresponding actual Git read and ref tests.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:40:59Z` and the exact landed tree.
