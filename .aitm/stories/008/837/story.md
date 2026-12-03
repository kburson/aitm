---
schema: "aitm.story/v0"
id: 837
title: "[External adapters G06 literal route budget follow-up] Reduce redundant Git probes for Usage leased file publication"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/837"
parent: 642
children: []
blocking: [694]
blocked-by: [653]
created: "2026-12-03T13:02:16Z"
updated: "2026-12-03T13:55:25Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Reduce redundant Git probes for Usage leased file publication

Part of #642 and required for #694. Depends on #653. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use one bounded selected Git configuration read for the simple exact local file route. Fast-path only when the complete relevant record set establishes one exact fetch URL, no distinct push URL and no rewrites. Use existing full route checks for ambiguous or configured network routes; keep refusal and retry behavior, uncached call-time authority, exact lease and successful native object transfer, existing readback tests and all descendant accounting.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:59:07Z` and the exact landed tree.
