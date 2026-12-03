---
schema: "aitm.story/v0"
id: 685
title: "[External adapters R07] Route Usage capture through a bounded process adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/685"
parent: 642
children: []
blocking: [686, 689, 695]
blocked-by: [647]
created: "2026-12-02T14:37:08Z"
updated: "2026-12-03T05:23:18Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage capture through a bounded process adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/685)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Usage child capture
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Separate launched process, stream bounds and cancellation from provider parsing and receipt logic.

Primary locations: packages/aitm-usage/src/aitm_usage/effort/capture.py, packages/aitm-usage/tests/test_effort_capture.py.

## Acceptance

- [ ] Keep real timeout, output bound with inherited pipe, and cancellation/reaping using synthetic children. Keep provider callback payload and replay in units.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:27:06Z` and the exact landed tree.
