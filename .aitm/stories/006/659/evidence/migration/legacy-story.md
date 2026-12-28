---
schema: "aitm.story/v0"
id: 659
title: "[External adapters F02] Move Core lock and journal IO behind the filesystem adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/659"
parent: 642
children: []
blocking: [662, 695, 764]
blocked-by: [658]
created: "2026-12-02T14:36:51Z"
updated: "2026-12-03T05:14:48Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Move Core lock and journal IO behind the filesystem adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/659)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · F01

## Scope

Expose an advisory lock guard and durable write/append operations, preserving existing custody and path selection.

Primary locations: packages/aitm-core/src/aitm_core/store/gate.py, packages/aitm-core/src/aitm_core/store/fetch.py, packages/aitm-core/src/aitm_core/setup/journal.py.

## Acceptance

- [ ] Replace the C06 workflow test with a true process competitor and release check. Inject fsync failure and preserve existing failure mapping.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:14:16Z` and the exact landed tree.
