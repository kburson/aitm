---
schema: "aitm.story/v0"
id: 801
title: "[External adapters G07 ownership follow-up] Bind the bounded TIA Git runner to its adapter owner"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/801"
parent: 642
children: []
blocking: [695, 827]
blocked-by: [654, 665]
created: "2026-12-03T08:44:24Z"
updated: "2026-12-03T09:37:20Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Bind the bounded TIA Git runner to its adapter owner

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/801)

Part of #642. Blocks #695. Estimated active effort **1 hours**. Dependencies #654 #665. Deliver independently to `trunk`.

Place the TIA bounded Git subprocess and its output pipe reads under the existing selected GitReader adapter. Preserve one deadline, byte budget, stdin, stdout, stderr and fail-closed behavior. Retain the seeded native endpoint witness and existing fake failure cases. Add no new Git path or runtime behavior.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:37:09Z` and the exact landed tree.
