---
schema: "aitm.story/v0"
id: 647
title: "[External adapters C03] Guard native filesystem, SQLite and process ownership"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/647"
parent: 642
children: []
blocking: [658, 661, 663, 665, 679, 685, 687, 688, 690, 691, 692, 695, 755]
blocked-by: [645]
created: "2026-12-02T14:36:44Z"
updated: "2026-12-03T03:22:28Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Guard native filesystem, SQLite and process ownership

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/647)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Extend the ownership check to native IO, sqlite and process launch, with explicit adapter symbols and typed composition sites.

Primary locations: tools/ci, packages/aitm-core, packages/aitm-usage.

## Acceptance

- [ ] Reject tests for raw sqlite connect, subprocess aliases and representative pathlib state writes outside an allowed boundary. Assert production cannot select replay, fakes or incompatible weaker runtimes. Keep existing exceptions individually tracked.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Scoped pickup](plan/pickup.md).

[Trunk PR #708](https://github.com/kburson/aitm/pull/708).

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:22:09Z` and the exact landed tree.
