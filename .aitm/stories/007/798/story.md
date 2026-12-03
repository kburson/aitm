---
schema: "aitm.story/v0"
id: 798
title: "[External adapters F07 workspace follow-up] Route TIA runtime workspace files through a selected adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/798"
parent: 642
children: []
blocking: [695]
blocked-by: [665, 799]
created: "2026-12-03T08:44:03Z"
updated: "2026-12-03T09:40:02Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route TIA runtime workspace files through a selected adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/798)

Part of #642. Blocks #695. Estimated active effort **4 hours**. Dependencies #665. Deliver independently to `trunk`.

Own TIA local runtime scratch allocation, cache links, staged pytest observer verification and descriptor-bound receipt reads. Keep process execution and control file policy in their separate stories. Use a small native witness for exact observer or receipt bytes and link or replacement refusal, with fake policy and failed setup tests.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:43:40Z` and the exact landed tree.
