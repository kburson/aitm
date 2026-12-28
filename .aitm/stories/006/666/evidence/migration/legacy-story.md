---
schema: "aitm.story/v0"
id: 666
title: "[External adapters F09] Qualify Usage atomic backup and export publication"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/666"
parent: 642
children: []
blocking: [695, 769, 779, 780]
blocked-by: [661]
created: "2026-12-02T14:36:56Z"
updated: "2026-12-03T06:35:04Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify Usage atomic backup and export publication

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/666)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · F05

## Scope

Route native no-replace and exchange through the host adapter and preserve existing destination identity.

Primary locations: packages/aitm-usage/src/aitm_usage/host_fs.py, packages/aitm-usage/src/aitm_usage/backup.py, packages/aitm-usage/src/aitm_usage/export.py.

## Acceptance

- [ ] Test native no-replace and exchange and inject unsupported primitive and fsync failure. Move backup policy out of the physical witness.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:38:29Z` and the exact landed tree.
