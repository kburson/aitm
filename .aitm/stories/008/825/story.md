---
schema: "aitm.story/v0"
id: 825
title: "[External adapters G08 budget follow-up] Seed exact dashboard Git objects without setup launches"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/825"
parent: 642
children: []
blocking: [694]
blocked-by: [655]
created: "2026-12-03T12:38:11Z"
updated: "2026-12-03T12:59:33Z"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Seed exact dashboard Git objects without setup launches

Part of #642 and required for #694. Depends on #655. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use canonical local loose Git objects to seed the existing native dashboard witness. Preserve selected-runtime identity, exact nested regular bytes and mode, symbolic file refusal, and real checkout discovery. Account for all native starts and retire only redundant fixture Git initialization, add and commit calls.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:03:11Z` and the exact landed tree.
