---
schema: "aitm.story/v0"
id: 663
title: "[External adapters F06] Qualify Usage native watcher adapters"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/663"
parent: 642
children: []
blocking: [695, 829]
blocked-by: [647]
created: "2026-12-02T14:36:54Z"
updated: "2026-12-03T10:40:08Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify Usage native watcher adapters

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/663)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem watch
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Keep WatchSet public and select the backend explicitly. Route watch-native operations through Linux and Darwin backends.

Primary locations: packages/aitm-usage/src/aitm_usage/host_watch.py, packages/aitm-usage/tests/test_host_watch.py, packages/aitm-usage/native-tests/test_darwin_watch.py.

## Acceptance

- [ ] Prove events, overflow/recovery where supported, root replacement and teardown. Drive monitor scheduler state through a fake watcher.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:39:43Z` and the exact landed tree.
