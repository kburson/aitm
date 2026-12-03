---
schema: "aitm.story/v0"
id: 842
title: "[External adapters G02 sync recovery follow-up] Route Core sync recovery ref reads through selected Git"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/842"
parent: 695
children: []
blocking: [695]
blocked-by: [831]
created: "2026-12-03T13:15:09Z"
updated: "2026-12-03T14:09:42Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Core sync recovery ref reads through selected Git

Sub-issue of #695 within #642. Depends on #831. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route both retained recovery ref reads through one typed exact Git operation. Preserve revision identity, resolution errors and recovery authorization, and retain fake-backed retry/conflict workflows. Reuse the existing native exact ref witness when its operation matches.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:13:03Z` and the exact landed tree.
