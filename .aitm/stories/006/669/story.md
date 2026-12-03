---
schema: "aitm.story/v0"
id: 669
title: "[External adapters H03] Route board issue and relationship reads through GraphQL operations"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/669"
parent: 642
children: []
blocking: [670, 676]
blocked-by: [667]
created: "2026-12-02T14:36:58Z"
updated: "2026-12-03T04:21:21Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route board issue and relationship reads through GraphQL operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/669)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub GraphQL
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H01

## Scope

Own typed repository/ref, issue and nested relation pagination. Preserve orientation and projection in the callers.

Primary locations: tools/board_sync/blocked_by.py, tools/board_sync/local_sync.py.

## Acceptance

- [ ] Prove request and variable shapes for both issue selections, ref and nested queries, with absent, partial and stale cases.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:26:12Z` and the exact landed tree.
