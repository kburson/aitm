---
schema: "aitm.story/v0"
id: 668
title: "[External adapters H02] Route PR and Actions evidence reads through typed REST operations"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/668"
parent: 642
children: []
blocking: [675, 677, 762, 777]
blocked-by: [667]
created: "2026-12-02T14:36:57Z"
updated: "2026-12-03T04:04:08Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route PR and Actions evidence reads through typed REST operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/668)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub REST
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H01

## Scope

Use typed methods for PR/run/job/artifact and archive reads. Preserve evidence-policy code and provenance outside transport.

Primary locations: tools/ci/verify_pr.py, tools/ci/ci_scheduled_shadow.py, tools/ci/ci_fast_story_shadow.py.

## Acceptance

- [ ] Replay authorized and missing resources through the actual adapter with stubbed transport. Verify pagination, archive identity and readback limits.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:03:02Z` and the exact landed tree.
