---
schema: "aitm.story/v0"
id: 827
title: "[External adapters G07 budget follow-up] Combine TIA native Git root and object-format discovery"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/827"
parent: 642
children: []
blocking: [694]
blocked-by: [801]
created: "2026-12-03T12:38:15Z"
updated: "2026-12-03T13:13:43Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Combine TIA native Git root and object-format discovery

Part of #642 and required for #694. Depends on #801. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Consolidate root and object-format discovery into one selected Git invocation while retaining the independent version handshake, pin validation, exact path bytes, unsupported-runtime refusal, empty and malformed output handling and the existing native TIA witness. Preserve root names with embedded or trailing newlines.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:18:04Z` and the exact landed tree.
