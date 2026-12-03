---
schema: "aitm.story/v0"
id: 783
title: "[External adapters F05 follow-up] Route Usage installer input and runtime reads through the filesystem adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/783"
parent: 642
children: []
blocking: [695]
blocked-by: [661, 769]
created: "2026-12-03T07:26:39Z"
updated: "2026-12-03T08:02:27Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage installer input and runtime reads through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/783)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #661, #769

## Scope

Route `_open_parent`, `_read_owned`, `_inspect_surface`, and executable checks for the interpreter and verified launcher through the existing selected filesystem adapter. Preserve confined absolute ancestry, root-or-current-user approval, ACL, no-follow and byte/mode/digest refusal. Keep installer policy and service process decisions on fakes. Run the existing native exact interpreter/link/launcher proof.

## Acceptance

- [ ] Retire the exact direct calls in this scope and preserve existing operation behavior and refusal.
- [ ] Exercise the native adapter with named fake successors for any moved policy assertions.
- [ ] Independently review the exact signed candidate and verify landed trunk.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:07:13Z` and the exact landed tree.
