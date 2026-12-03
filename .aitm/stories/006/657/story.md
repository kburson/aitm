---
schema: "aitm.story/v0"
id: 657
title: "[External adapters G11] Put Core leased push and exact readback behind the Git adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/657"
parent: 642
children: []
blocking: [694, 802, 820]
blocked-by: [649]
created: "2026-12-02T14:36:51Z"
updated: "2026-12-03T05:58:18Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Put Core leased push and exact readback behind the Git adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/657)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · G03

## Scope

Move literal endpoint push and status translation into the adapter. Keep AITM recovery and write admission on typed outcomes.

Primary locations: packages/aitm-core/src/aitm_core/store/publication.py, packages/aitm-core/src/aitm_core/store/reconcile.py.

## Acceptance

- [ ] Prove a winner and stale lease with exact readback. Reuse G03 bare-repo setup where that preserves the budget. Stub status permutations.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:05:33Z` and the exact landed tree.
