---
schema: "aitm.story/v0"
id: 671
title: "[External adapters H05] Route scheduled advisory reads and writes through GitHub operations"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/671"
parent: 642
children: []
blocking: [675, 676, 678, 855]
blocked-by: [667]
created: "2026-12-02T14:36:59Z"
updated: "2026-12-03T06:32:27Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route scheduled advisory reads and writes through GitHub operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/671)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub REST and GraphQL
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H01

## Scope

Use typed issue/read-editor, optional attempt and additive PATCH methods with explicit missing-versus-error behavior.

Primary locations: tools/ci/scheduled_sweep_flag.py.

## Acceptance

- [ ] Replay exact target, 404, unexpected response and update/readback, preserving existing advisory authority.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:31:57Z` and the exact landed tree.
