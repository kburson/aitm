---
schema: "aitm.story/v0"
id: 682
title: "[External adapters R04] Narrow installed wheel and extension discovery contracts"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/682"
parent: 642
children: []
blocking: [695]
blocked-by: [679]
created: "2026-12-02T14:37:06Z"
updated: "2026-12-03T10:40:19Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Narrow installed wheel and extension discovery contracts

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/682)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Python packaging and entry points
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · R01

## Scope

Expose metadata discovery behind a selectable Python entry-point adapter. Keep a clean installed CLI smoke and one extension discovery/load check.

Primary locations: packages/aitm-core/src/aitm_core/ext/discovery.py, packages/aitm-core/tests/integration/test_c01.py, packages/aitm-core/tests/integration/test_c63.py.

## Acceptance

- [ ] Start outside the checkout. Move command schema, route/port errors and committed extension/provider policy to unit tests.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:44:41Z` and the exact landed tree.
