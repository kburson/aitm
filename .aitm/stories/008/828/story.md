---
schema: "aitm.story/v0"
id: 828
title: "[External adapters G01 repository ownership follow-up] Verify exact selected Core Repository Git ownership"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/828"
parent: 642
children: []
blocking: [695]
blocked-by: [781]
created: "2026-12-03T12:38:49Z"
updated: "2026-12-03T13:18:54Z"
estimate: {"agent-hours": 1.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Verify exact selected Core Repository Git ownership

Part of #642 and required for #695. Depends on #781. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Register only installed Git calls already inside five named Repository adapter methods. Preserve selection and external behavior. Reuse the native pinned read witness and verify exact create, parent and origin behavior using a disposable native Git repository, separate from product policy.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:22:18Z` and the exact landed tree.
