---
schema: "aitm.story/v0"
id: 670
title: "[External adapters H04] Route board GraphQL writes through typed operations"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/670"
parent: 642
children: []
blocking: [676]
blocked-by: [669]
created: "2026-12-02T14:36:59Z"
updated: "2026-12-03T06:50:16Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route board GraphQL writes through typed operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/670)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub GraphQL
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H03

## Scope

Own expected-base commit, field set/clear and dependency add/remove endpoints. Keep reconciliation and retry policy in the callers.

Primary locations: tools/board_sync/blocked_by.py, tools/board_sync/local_sync.py.

## Acceptance

- [ ] Test every #631 board mutation request and typed result, stale head and readback mismatch. Create no real issue or PR.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:53:57Z` and the exact landed tree.
