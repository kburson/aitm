---
schema: "aitm.story/v0"
id: 812
title: "[External adapters R11 process ownership follow-up] Register native Usage process identity under its adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/812"
parent: 642
children: []
blocking: [695]
blocked-by: [689]
created: "2026-12-03T10:32:34Z"
updated: "2026-12-03T10:54:58Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Register native Usage process identity under its adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/812)

Part of #642. Blocks #695. Estimated active effort **1 hours**. Dependencies #689. Deliver independently to `trunk`.

Place the seven residual procfs reads and exact process image helpers under existing NativeProcessObserver ownership after confirming sole production call paths. Preserve descriptor and configured procfs validation and selected runtime behavior. Reuse the credentialless native process custody witness and fake process identity changes. Add no provider launch or duplicate native replay.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/ae76528e33931165f743105c36c4ff387ca8893c/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:59:16Z` and the exact landed tree.
