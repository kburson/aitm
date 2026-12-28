---
schema: "aitm.story/v0"
id: 648
title: "[External adapters G01] Inject Git executable into Core repository reads"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/648"
parent: 642
children: []
blocking: [649, 650, 651, 680, 781, 831]
blocked-by: [645]
created: "2026-12-02T14:36:45Z"
updated: "2026-12-03T03:32:04Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Inject Git executable into Core repository reads

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/648)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Give Repository a selectable Git runner with an immutable executable/environment profile. Keep public Repository inputs compatible and its subprocess stub injectable.

Primary locations: packages/aitm-core/src/aitm_core/store/objects.py, packages/aitm-core/tests/unit/test_git_adapter_contract.py.

## Acceptance

- [ ] Pin commit/tree, binary and missing blob results. Check cwd, replacement-ref isolation, stdin framing and malformed response mapping.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:30:59Z` and the exact landed tree.
