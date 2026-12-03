---
schema: "aitm.story/v0"
id: 650
title: "[External adapters G02] Move linked worktree and ref transactions into the Core adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/650"
parent: 642
children: []
blocking: [694, 781, 833]
blocked-by: [648]
created: "2026-12-02T14:36:46Z"
updated: "2026-12-03T04:33:26Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Move linked worktree and ref transactions into the Core adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/650)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · G01

## Scope

Expose typed worktree listing and expected-old ref transaction operations. Reuse them from the mutation gate.

Primary locations: packages/aitm-core/src/aitm_core/store/gate.py, packages/aitm-core/src/aitm_core/store/objects.py, packages/aitm-core/tests/integration/test_c08_git_adapter.py.

## Acceptance

- [ ] Call production operations on a linked dirty checkout. A successful update preserves index and bytes and a stale update preserves the winner.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:32:47Z` and the exact landed tree.
