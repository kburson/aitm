---
schema: "aitm.story/v0"
id: 820
title: "[External adapters G11 budget follow-up] Qualify the native Core leased file transport below ten Git starts"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/820"
parent: 642
children: []
blocking: [694]
blocked-by: [657]
created: "2026-12-03T12:22:13Z"
updated: "2026-12-03T12:39:57Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify the native Core leased file transport below ten Git starts

Part of #642 and required for #694. Depends on #657. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Share one bare file-transport fixture for real exact-lease publication and stale rejection on the same ref. Use the production literal transport to get the authoritative winning ref after rejection. Preserve receive-side connectivity and descendant accounting, stable node IDs, send/receive isolation and normal named/network behavior. Enforce fewer than ten launches for all phases in the calibrated observer and maintain the separate aggregate and platform requirements.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T12:44:10Z` and the exact landed tree.
