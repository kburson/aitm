---
schema: "aitm.story/v0"
id: 836
title: "[External adapters R02 process observer follow-up] Calibrate Linux accounting for the native configured hook"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/836"
parent: 642
children: []
blocking: [694]
blocked-by: [782]
created: "2026-12-03T13:01:23Z"
updated: "2026-12-03T13:51:03Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Calibrate Linux accounting for the native configured hook

Part of #642 and required for #694. Depends on #782. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Observe the existing native relative Git hook without changing the production hook or the witness contract. Preserve exact Git executable classification, validated non-Git child custody, full process ancestry and stage attribution, complete drain and current fail-closed behavior. Refuse unknown paths, directory state or executable identities. Keep calibration and an exact named receipt separate from the multi-host aggregate.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:54:27Z` and the exact landed tree.
