---
schema: "aitm.story/v0"
id: 878
title: "[External adapters C04 follow-up] Establish the isolated macOS and Windows sweep"
kind: "story"
state: "review"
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

- [ ] Batch the current native witnesses in the isolated scheduled and manual workflow, one job per affected platform.
- [ ] Bind evidence to the exact tested trunk SHA and Actions attempt.
- [ ] Verify the workflow wiring on Linux and keep native jobs off the required Linux path.
- [ ] Coordinate activation with the retirement of regular duplicate triggers. Use the next approved isolated sweep for hosted verification.

[Exact Linux candidate and review checks](https://github.com/kburson/aitm/pull/881).
