---
schema: "aitm.story/v0"
id: 778
title: "[External adapters F05 follow-up] Route Usage transcript snapshot reads through the filesystem adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/778"
parent: 642
children: []
blocking: [695, 811]
blocked-by: [772]
created: "2026-12-03T07:08:45Z"
updated: "2026-12-03T08:39:04Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage transcript snapshot reads through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/778)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #772

## Scope

Move exact transcript snapshot open, descriptor metadata, positional reads, and post-read identity checks through the selected filesystem adapter. Preserve bounded byte reads, no-follow and single-link restrictions, retry and resnapshot behavior, and distinguish fake parser/routing checks from native file replacement and byte proof.

## Acceptance

- [ ] Retire the exact legacy calls in this scope and preserve existing caller and refusal behavior.
- [ ] Demonstrate the external operation through the production adapter, with named fake successors for any moved workflow assertions.
- [ ] Independently review the exact candidate and verify hosted CI and the landed trunk revision.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:38:40Z` and the exact landed tree.
