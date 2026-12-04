---
schema: "aitm.story/v0"
id: 676
title: "[External adapters H10] Qualify authenticated GraphQL board operations"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/676"
parent: 642
children: []
blocking: [696]
blocked-by: [669, 670, 671]
created: "2026-12-02T14:37:03Z"
updated: "2026-12-03T23:45:31Z"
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

Use the existing account’s authenticated GitHub CLI with approved disposable repository, issue, field and branch fixtures for cursor queries and supported mutation families.

Primary locations: tools/board_sync GitHub adapter and dedicated qualification entry point.

## Acceptance

- [x] Check real cursor and nested behavior, mutation readback, stale mapping and cleanup. Block on missing approval, fixtures or required capability. Create no live issues or PRs.
- [x] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [x] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

## Qualification

The exact candidate passed the live GraphQL probe under the existing account. The witness verified cursor behavior, field and dependency changes, and the expected-head branch mutation with a compensating commit restoring the original bytes. [Live qualification receipt](plan/graphql-same-account-evidence.md).

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T23:45:20Z` and the exact landed tree.
