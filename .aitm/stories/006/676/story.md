---
schema: "aitm.story/v0"
id: 676
title: "[External adapters H10] Qualify authenticated GraphQL board operations"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/676"
parent: 642
children: []
blocking: [696]
blocked-by: [669, 670, 671]
created: "2026-12-02T14:37:03Z"
updated: "2026-12-03T23:41:47Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify authenticated GraphQL board operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/676)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub GraphQL live
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H03, H04, H05

## Scope

Use a pre-provisioned repository, issues, field and isolated branch with scoped credentials for cursor queries and supported mutation families.

Primary locations: tools/board_sync GitHub adapter and dedicated qualification entry point.

## Acceptance

- [ ] Check real cursor and nested behavior, mutation readback, stale mapping and cleanup. Block on missing approval, fixtures or required capability. Create no live issues or PRs.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Execution is blocked until an isolated pre-provisioned GitHub target, exact fixtures and scoped credentials are separately approved and available. Fixture-only coverage leaves live qualification open.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

## Qualification hold

The [credentialless GraphQL preparation](https://github.com/kburson/aitm/pull/775) passed its fake-provider checks. Live qualification awaits approved pre-existing issue, project field and isolated nondefault branch fixtures, a scoped credential, exclusive fixture custody and approval to retain the probe and compensating branch history. No live qualification or fixture writes ran.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T23:45:20Z` and the exact landed tree.
