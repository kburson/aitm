---
schema: "aitm.story/v0"
id: 681
title: "[External adapters R03] Retain one real locked uv prepare and offline reuse contract"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/681"
parent: 642
children: []
blocking: [695, 800]
blocked-by: [662, 679]
created: "2026-12-02T14:37:06Z"
updated: "2026-12-03T09:21:54Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Retain one real locked uv prepare and offline reuse contract

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/681)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · uv
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · F04, R01

## Scope

Expose installer version, locked prepare and reuse on a typed uv adapter. Keep authorization, receipt and policy binding in workflow code.

Primary locations: packages/aitm-core/src/aitm_core/verification/provision.py, packages/aitm-core/tests/integration/test_c34.py, packages/aitm-core/tests/integration/test_c35.py.

## Acceptance

- [ ] Use loopback wheel origin and verify zero origin hits in offline reuse, no working-tree .venv and useful process/error evidence.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:25:23Z` and the exact landed tree.
