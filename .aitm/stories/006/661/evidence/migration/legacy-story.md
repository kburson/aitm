---
schema: "aitm.story/v0"
id: 661
title: "[External adapters F05] Put Usage private paths and ACLs behind the host adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/661"
parent: 642
children: []
blocking: [664, 666, 692, 769, 772, 783, 784]
blocked-by: [647]
created: "2026-12-02T14:36:53Z"
updated: "2026-12-03T05:22:37Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Put Usage private paths and ACLs behind the host adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/661)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Use host-selected filesystem operations for ACL and confined opens. Preserve private authority and fail-closed outcomes.

Primary locations: packages/aitm-usage/src/aitm_usage/host_fs.py, packages/aitm-usage/src/aitm_usage/ledger.py.

## Acceptance

- [ ] Use real macOS and Linux ACL and confined-open proofs. Assert unsupported host and wrong authority refuse.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:22:20Z` and the exact landed tree.
