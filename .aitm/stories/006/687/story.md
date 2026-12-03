---
schema: "aitm.story/v0"
id: 687
title: "[External adapters R08] Move Usage local socket transport behind an IPC adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/687"
parent: 642
children: []
blocking: [686, 689, 695]
blocked-by: [647]
created: "2026-12-02T14:37:10Z"
updated: "2026-12-03T05:31:30Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Move Usage local socket transport behind an IPC adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/687)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Usage Unix IPC
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Own socket path binding, peer checks, framing, limits and connection lifecycle in an OS-selected adapter.

Primary locations: packages/aitm-usage/src/aitm_usage/monitor_control.py, packages/aitm-usage/src/aitm_usage/sources/hooks.py, packages/aitm-usage/src/aitm_usage/supervisor.py.

## Acceptance

- [ ] Exercise real socket round trip, bounded bytes and replaced endpoint refusal. Drive scheduler decisions with typed fake IPC.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:36:39Z` and the exact landed tree.
