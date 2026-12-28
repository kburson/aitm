---
schema: "aitm.story/v0"
id: 652
title: "[External adapters G05] Select the Git runtime for Usage pinned inputs"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/652"
parent: 642
children: []
blocking: [694, 752, 834]
blocked-by: [645]
created: "2026-12-02T14:36:47Z"
updated: "2026-12-03T03:36:04Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select the Git runtime for Usage pinned inputs

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/652)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Keep PinnedTree as the typed read boundary and inject its Git executable and offline process runner without a Core dependency.

Primary locations: packages/aitm-usage/src/aitm_usage/effort/pinned_inputs.py.

## Acceptance

- [ ] Assert exact pins and bytes, runtime selection and no fetch/network. Reuse a unique real byte-read witness only if this implementation lacks one.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:35:14Z` and the exact landed tree.
