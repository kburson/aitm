---
schema: "aitm.story/v0"
id: 800
title: "[External adapters R10 TIA follow-up] Route TIA local uv and pytest through typed process adapters"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/800"
parent: 642
children: []
blocking: [695]
blocked-by: [688, 681]
created: "2026-12-03T08:44:17Z"
updated: "2026-12-03T09:50:22Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route TIA local uv and pytest through typed process adapters

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/800)

Part of #642. Blocks #695. Estimated active effort **3 hours**. Dependencies #688 #681. Deliver independently to `trunk`.

Replace the local TIA raw process launch helper with selected uv and pytest operations. Preserve executable choice, locked preparation, flags, approved environment, deadlines and evidence semantics. Verify exact requests and failure mapping with fake launches and reuse minimal existing native runtime proof. Keep filesystem workspace setup independent.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:53:50Z` and the exact landed tree.
