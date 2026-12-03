---
schema: "aitm.story/v0"
id: 784
title: "[External adapters F09 follow-up] Route Usage installer runtime and receipt writes through the filesystem adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/784"
parent: 642
children: []
blocking: [695]
blocked-by: [661, 769]
created: "2026-12-03T07:26:43Z"
updated: "2026-12-03T08:23:20Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage installer runtime and receipt writes through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/784)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #661, #769

## Scope

Route `_write_runtime_file`, launch agent definition write/replace/remove and install operation receipt cleanup through the selected private filesystem adapter. Preserve exclusive creation, captured owner and mode, exact saved bytes, fsync/replace order, and failure compensation. Use the normal install entrypoint, fake service policy, and the minimal existing native custody witness. Keep version-pruning and venv bootstrap separate.

## Acceptance

- [ ] Retire the exact direct calls in this scope and preserve existing operation behavior and refusal.
- [ ] Exercise the native adapter with named fake successors for any moved policy assertions.
- [ ] Independently review the exact signed candidate and verify landed trunk.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:30:07Z` and the exact landed tree.
