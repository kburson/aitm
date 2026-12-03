---
schema: "aitm.story/v0"
id: 799
title: "[External adapters F07 controls follow-up] Route TIA verified control reads through the snapshot adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/799"
parent: 642
children: []
blocking: [695, 798]
blocked-by: [665]
created: "2026-12-03T08:44:09Z"
updated: "2026-12-03T09:28:10Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route TIA verified control reads through the snapshot adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/799)

Part of #642. Blocks #695. Estimated active effort **2 hours**. Dependencies #665. Deliver independently to `trunk`.

Read TIA suite, policy, config, lock and dependency-edge bytes through verified snapshot custody. Keep comparison, selection, fallback and digest policy fake-backed and reuse the native exact-byte and refusal witness. Exclude runtime setup and process launch.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:32:44Z` and the exact landed tree.
