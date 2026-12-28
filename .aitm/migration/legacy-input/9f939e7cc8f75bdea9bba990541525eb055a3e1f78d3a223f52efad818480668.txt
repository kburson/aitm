---
schema: "aitm.story/v0"
id: 779
title: "[External adapters F09 follow-up] Route Usage backup bundle bytes through the filesystem adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/779"
parent: 642
children: []
blocking: [695, 813, 832]
blocked-by: [666, 693]
created: "2026-12-03T07:08:48Z"
updated: "2026-12-03T08:59:44Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage backup bundle bytes through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/779)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #666, #693

## Scope

Move backup bundle readback, file copy, and exclusive file creation through the selected private filesystem adapter. Preserve descriptor custody, length/digest, modes, fsync and existing no-clobber publication. Cover operations with the existing native bundle checks and fake failure/policy tests. Limit this story to backup file custody and leave SQLite migration and other publication paths to their owning stories.

## Acceptance

- [ ] Retire the exact legacy calls in this scope and preserve existing caller and refusal behavior.
- [ ] Demonstrate the external operation through the production adapter, with named fake successors for any moved workflow assertions.
- [ ] Independently review the exact candidate and verify hosted CI and the landed trunk revision.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:57:57Z` and the exact landed tree.
