---
schema: "aitm.story/v0"
id: 662
title: "[External adapters F04] Route Core hook installation and cache files through the filesystem adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/662"
parent: 642
children: []
blocking: [680, 681, 695]
blocked-by: [658, 659]
created: "2026-12-02T14:36:53Z"
updated: "2026-12-03T06:22:03Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Core hook installation and cache files through the filesystem adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/662)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · F01, F02

## Scope

Use filesystem ops for native hook file installation, cache locking, readback and publication. Keep policy callers typed.

Primary locations: packages/aitm-core/src/aitm_core/setup/hooks.py, packages/aitm-core/src/aitm_core/verification/provision.py.

## Acceptance

- [ ] Check executable mode, safe replacement and receipt-file durability. Reuse filesystem lock evidence from F02.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:25:54Z` and the exact landed tree.
