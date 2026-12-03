---
schema: "aitm.story/v0"
id: 777
title: "[External adapters H02 follow-up] Route CI repair evidence through typed REST"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/777"
parent: 642
children: []
blocking: [695, 795, 819]
blocked-by: [762, 668]
created: "2026-12-03T07:08:41Z"
updated: "2026-12-03T08:46:35Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route CI repair evidence through typed REST

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/777)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #762, #668

## Scope

Replace legacy endpoint strings used to authenticate a nominated repair with the existing typed evidence client. Bind protected planning, exact ancestry, Git objects, and merged PR readback. Keep trust decisions and incomplete, wrong ancestry, or custody outcomes fake-backed. Use credentialless request/response replay at the existing adapter. No authorization to exercise live fixtures.

## Acceptance

- [ ] Retire the exact legacy calls in this scope and preserve existing caller and refusal behavior.
- [ ] Demonstrate the external operation through the production adapter, with named fake successors for any moved workflow assertions.
- [ ] Independently review the exact candidate and verify hosted CI and the landed trunk revision.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:51:46Z` and the exact landed tree.
