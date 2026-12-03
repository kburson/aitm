---
schema: "aitm.story/v0"
id: 649
title: "[External adapters G03] Move Core exact remote observation and fetch into typed operations"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/649"
parent: 642
children: []
blocking: [657, 694]
blocked-by: [648]
created: "2026-12-02T14:36:46Z"
updated: "2026-12-03T05:04:07Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Move Core exact remote observation and fetch into typed operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/649)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · G01

## Scope

Move exact remote observation and pinned candidate fetch behind Core Git operations. Leave candidate admission and journals at the caller.

Primary locations: packages/aitm-core/src/aitm_core/store/fetch.py.

## Acceptance

- [ ] Read a known pinned ref from a seeded bare repo and verify exact candidate isolation. Stub missing ref and transport errors.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:08:18Z` and the exact landed tree.
