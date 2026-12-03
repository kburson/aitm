---
schema: "aitm.story/v0"
id: 678
title: "[External adapters H12] Route relay dispatch and advisory jobs through hosted adapters"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/678"
parent: 642
children: []
blocking: [695]
blocked-by: [667, 671]
created: "2026-12-02T14:37:04Z"
updated: "2026-12-03T06:44:26Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route relay dispatch and advisory jobs through hosted adapters

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/678)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub operational workflows
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H01, H05

## Scope

Swap AITM-owned dispatch and advisory shell API requests for supported entry points. Preserve event, target and credentials. Land the tested relay template or reusable entry point in its story PR to trunk. Then publish the existing planning relay operationally on planning, pinned to those landed bytes, and record exact target and authenticated readback.

Primary locations: tools/board_sync/planning-relay.yml, .github/workflows/scheduled-sweep-flag.yml, tools/ci/scheduled_sweep_flag.py.

## Acceptance

- [ ] Verify exact dispatch and ref in fixture, and exercise the existing scheduled readback without broadening permissions.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:47:56Z` and the exact landed tree.
