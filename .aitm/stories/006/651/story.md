---
schema: "aitm.story/v0"
id: 651
title: "[External adapters G04] Route review patch application through the Git adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/651"
parent: 642
children: []
blocking: [694]
blocked-by: [648]
created: "2026-12-02T14:36:47Z"
updated: "2026-12-03T07:16:34Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route review patch application through the Git adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/651)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · G01

## Scope

Expose an isolated patch application operation taking cwd and exact stdin bytes. Preserve environmental isolation and error translation.

Primary locations: packages/aitm-core/src/aitm_core/reviews/patches.py, packages/aitm-core/tests/integration/test_c24.py.

## Acceptance

- [ ] Assert exact final bytes and untouched foreign repo through the public adapter. Keep reconstruction and rounds in unit tests.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:21:23Z` and the exact landed tree.
