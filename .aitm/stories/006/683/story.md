---
schema: "aitm.story/v0"
id: 683
title: "[External adapters R05] Qualify the macOS sandbox lane adapter directly"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/683"
parent: 642
children: []
blocking: [695]
blocked-by: [679]
created: "2026-12-02T14:37:07Z"
updated: "2026-12-03T10:09:27Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify the macOS sandbox lane adapter directly

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/683)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · macOS containment
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · R01

## Scope

Use MacOSLane with explicit launch/capability input and process adapter; remove lifecycle fixtures from native proof.

Primary locations: packages/aitm-core/src/aitm_core/verification/containment_macos.py, packages/aitm-core/tests/integration/test_c36.py.

## Acceptance

- [ ] Run a real child and descendant with scratch writes and outside read/write/network denial. Demonstrate unsupported helper refusal under fake capability input.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:12:48Z` and the exact landed tree.
