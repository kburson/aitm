---
schema: "aitm.story/v0"
id: 797
title: "[External adapters F07 capability follow-up] Route TIA local filesystem capability probes through a selected adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/797"
parent: 642
children: []
blocking: [695]
blocked-by: [665]
created: "2026-12-03T08:43:29Z"
updated: "2026-12-03T09:15:21Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route TIA local filesystem capability probes through a selected adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/797)

Part of #642. Blocks #695. Estimated active effort **2 hours**. Dependencies #665. Deliver independently to `trunk`.

Own only the TIA private filesystem capability and exclusive-rename probes. Preserve no-follow, private directory and file modes, collision refusal and the supported host differences. Use the existing minimal native capability witness and a fake unsupported-host case. Keep uv, pytest and copied inputs outside this slice.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:19:11Z` and the exact landed tree.
