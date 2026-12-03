---
schema: "aitm.story/v0"
id: 660
title: "[External adapters F03] Isolate Core capture and review file access"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/660"
parent: 642
children: []
blocking: [695]
blocked-by: [658]
created: "2026-12-02T14:36:52Z"
updated: "2026-12-03T09:45:00Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Isolate Core capture and review file access

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/660)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · F01

## Scope

Expose confined bundle reads and copies with explicit mode handling and independent destination bytes.

Primary locations: packages/aitm-core/src/aitm_core/verification/capture.py, packages/aitm-core/src/aitm_core/reviews/portable.py, packages/aitm-core/src/aitm_core/reviews/native.py.

## Acceptance

- [ ] Extract C33 native evidence for links, file modes and independent copies. Unit-test manifest tamper, scopes and digest rules without native access.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:48:35Z` and the exact landed tree.
