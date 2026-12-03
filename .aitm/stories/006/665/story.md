---
schema: "aitm.story/v0"
id: 665
title: "[External adapters F07] Fence TIA and dashboard snapshot IO behind filesystem adapters"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/665"
parent: 642
children: []
blocking: [695, 797, 798, 799, 801]
blocked-by: [647]
created: "2026-12-02T14:36:55Z"
updated: "2026-12-03T08:59:34Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Fence TIA and dashboard snapshot IO behind filesystem adapters

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/665)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Route confined materialization, checked output-directory moves and file-check sandbox staging through typed filesystem operations.

Primary locations: tools/ci/tia/local.py, tools/ci/tia/snapshot.py, tools/story_dashboard/snapshot.py, tools/ci/file_checks.py.

## Acceptance

- [ ] Reject directory replacement, alias and partial output. Keep dashboard rendering, TIA selection and manifest policy on fakes.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:02:41Z` and the exact landed tree.
