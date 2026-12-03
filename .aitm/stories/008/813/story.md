---
schema: "aitm.story/v0"
id: 813
title: "[External adapters F09 restore queue follow-up] Route restore queue enumeration through the selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/813"
parent: 642
children: []
blocking: [695]
blocked-by: [779]
created: "2026-12-03T10:32:43Z"
updated: "2026-12-03T10:59:54Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route restore queue enumeration through the selected filesystem

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/813)

Part of #642. Blocks #695. Estimated active effort **1 hours**. Dependencies #779. Deliver independently to `trunk`.

Read restore queue membership using the selected private filesystem that owns its pinned directory. Keep validation, manifest checks and missing or unexpected queue outcomes in fake workflow tests. Reuse the native descriptor listing and backup bundle witness. Leave backup namespace creation, publication and durable sync for their own slice.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/ae76528e33931165f743105c36c4ff387ca8893c/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T11:04:11Z` and the exact landed tree.
