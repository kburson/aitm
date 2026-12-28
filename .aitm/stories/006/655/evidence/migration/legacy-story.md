---
schema: "aitm.story/v0"
id: 655
title: "[External adapters G08] Route dashboard and board planning reads through Git adapters"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/655"
parent: 642
children: []
blocking: [694, 825]
blocked-by: [645]
created: "2026-12-02T14:36:49Z"
updated: "2026-12-03T07:26:48Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route dashboard and board planning reads through Git adapters

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/655)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Use typed pinned tree/blob and checkout discovery operations. Keep board projection, timing and report policy outside the adapters.

Primary locations: tools/story_dashboard/evidence.py, tools/story_dashboard/snapshot.py, tools/board_sync/blocked_by.py.

## Acceptance

- [ ] Assert exact path and mode outcomes, read-only execution, and deterministic dashboard/board behavior against fakes.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:26:25Z` and the exact landed tree.
