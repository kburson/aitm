---
schema: "aitm.story/v0"
id: 781
title: "[External adapters C04 prerequisite] Reduce repeated Core Git repository discovery"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/781"
parent: 642
children: []
blocking: [694, 802, 828]
blocked-by: [648, 650]
created: "2026-12-03T07:13:44Z"
updated: "2026-12-03T08:12:32Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Reduce repeated Core Git repository discovery

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/781)

Part of #642 and prerequisite for #694. Pair with the [accepted design and reviewed plan](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #648, #650

## Scope

The selected Core Git adapter launches separate subprocesses to resolve common directory and object format for each Repository. Request both metadata values in one selected Git invocation while preserving literal branch validation, SHA-1 and supported SHA-256 lengths, linked-worktree identity, and unusual directory spelling. Audit caller and fake compatibility. This reduces repeated setup starts shared by the G01/G02/G03/G04/G11 witnesses. The full witness and matrix process budgets remain owned by #694.

## Acceptance

- [ ] Retain explicit selected Git and linked-worktree and object-format support. Preserve failure behavior and validate malformed replies without launching Git in workflow tests.
- [ ] Observe the prior and new Git process count across existing native fixture phases and descendants, without splitting or dropping assertions.
- [ ] Independently review and verify signed candidate, native gates and exact trunk.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:12:14Z` and the exact landed tree.
