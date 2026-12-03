---
schema: "aitm.story/v0"
id: 688
title: "[External adapters R10] Narrow pytest and xdist launcher contracts"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/688"
parent: 642
children: []
blocking: [695, 800, 847, 849]
blocked-by: [647, 656]
created: "2026-12-02T14:37:10Z"
updated: "2026-12-03T08:42:46Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Narrow pytest and xdist launcher contracts

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/688)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · CI subprocess
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03, G09

## Scope

Have typed CLI operations own child configuration and result contracts. Keep CI lane and evidence policy outside.

Primary locations: tools/ci/product_shards.py, tools/ci/core_shards.py, tools/ci/tests/test_pytest_evidence.py.

## Acceptance

- [ ] Prove actual pytest collection and phase evidence, including a real xdist worker run. Move receipt reconciliation rules to unit tests.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:42:30Z` and the exact landed tree.
