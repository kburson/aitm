---
schema: "aitm.story/v0"
id: 654
title: "[External adapters G07] Consolidate TIA Git launch and endpoint reads"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/654"
parent: 642
children: []
blocking: [694, 801]
blocked-by: [645]
created: "2026-12-02T14:36:49Z"
updated: "2026-12-03T04:15:43Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Consolidate TIA Git launch and endpoint reads

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/654)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Use the selectable TIA Git boundary for typed endpoint, tree, index and diff reads. Keep local/candidate selection in the caller.

Primary locations: tools/ci/tia/snapshot.py, tools/ci/tia/local.py, tools/ci/tia/probe.py, tools/ci/tests/test_tia_git_adapter.py.

## Acceptance

- [ ] Exercise the real standalone seeded endpoint in an explicit CI target. Stub process replies for local index, unusual path bytes, refusal and offline cases.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:13:59Z` and the exact landed tree.
