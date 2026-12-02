---
schema: "aitm.story/v0"
id: 646
title: "[External adapters C01] Inventory external calls and integration witnesses"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/646"
parent: 642
children: []
blocking: [645]
blocked-by: []
created: "2026-12-02T14:36:44Z"
updated: "2026-12-02T15:06:11Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Inventory external calls and integration witnesses

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/646)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · None

## Scope

Record caller, operation, runtime and transport, affected node IDs, proof owner, reviewed runner-only mechanisms and fixture-only limits. Resolve each entry against then-current trunk and forecast unchanged floor and ratio feasibility for the proposed classifications.

Primary locations: tools/ci/category_sweep_catalog.tsv, tools/ci/core_integration_durations.json, #631 inventories.

## Acceptance

- [ ] Reconcile checked-in manifests, actual pytest collection and standalone TIA. Verify no row lacks a disposition or story owner.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Pickup plan and exact trunk baseline](plan/pickup.md).

Linked PR [#700](https://github.com/kburson/aitm/pull/700) targets trunk. The collection baseline advanced to `fc956f6194acba5db88828796286235606cdc582` when #698 added seven Usage unit cases. Fresh collection and the inventory use that exact baseline.

[Independent exact-candidate source review](plan/source-review.md) accepted the revised inventory. Hosted CI passed. Trusted-verifier verification is tracked separately.

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-02T15:15:04Z` and the exact landed tree.
