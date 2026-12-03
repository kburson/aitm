---
schema: "aitm.story/v0"
id: 667
title: "[External adapters H01] Provide bounded GitHub REST and GraphQL transport"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/667"
parent: 642
children: []
blocking: [668, 669, 671, 673, 674, 678]
blocked-by: [645]
created: "2026-12-02T14:36:57Z"
updated: "2026-12-03T03:38:43Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Provide bounded GitHub REST and GraphQL transport

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/667)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub transport
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Add injectable GitHub transport operations for read, pagination and query with scoped credentials, selected gh binary, byte limits and host binding. Land without changing privileged jobs yet.

Primary locations: tools/ci/verify_pr.py, tools/board_sync/blocked_by.py, tools/ci/scheduled_sweep_flag.py.

## Acceptance

- [ ] Stub REST pagination and GraphQL variables, partial errors, authorization, rate/timeout and limits. Preserve callers' typed failures.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:42:48Z` and the exact landed tree.
