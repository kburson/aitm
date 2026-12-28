---
schema: "aitm.story/v0"
id: 878
title: "[External adapters C04 follow-up] Establish the isolated macOS and Windows sweep"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/878"
parent: 694
children: []
blocking: [694, 877, 879]
blocked-by: []
created: "2026-12-04T03:51:29Z"
updated: "2026-12-04T03:51:29Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Establish the isolated macOS and Windows sweep

Deliver one independently reviewed PR directly to trunk. Reuse the
[platform CI inventory](../../006/694/plan/platform-ci-inventory.md)
and the [deferred receipt policy](../../006/694/plan/deferred-platform-validation.md).

- [x] Batch the current native witnesses in the isolated scheduled and manual workflow, one job per affected platform.
- [x] Bind evidence to the exact tested trunk SHA and Actions attempt.
- [x] Verify the workflow wiring on Linux and keep native jobs off the required Linux path.
- [x] Coordinate activation with the retirement of regular duplicate triggers. Register deferred verification for the next isolated sweep.

[Exact Linux candidate and review checks](https://github.com/kburson/aitm/pull/881).

[Delivery and Agent Cost](retro/delivery.md) · [Deferred native receipt](retro/deferred-native-validation.md).
