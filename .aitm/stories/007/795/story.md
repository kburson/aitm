---
schema: "aitm.story/v0"
id: 795
title: "[External adapters H07 verifier follow-up] Retire the legacy trusted verifier GitHub client"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/795"
parent: 642
children: []
blocking: [695]
blocked-by: [777]
created: "2026-12-03T08:43:14Z"
updated: "2026-12-03T09:54:58Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Retire the legacy trusted verifier GitHub client

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/795)

Part of #642. Blocks #695. Estimated active effort **3 hours**. Dependencies #777. Deliver independently to `trunk`.

Complete the typed final ref, workflow and Git object reads on the existing evidence client. Remove the bounded legacy GitHub CLI after verifying the repair reader migrated. Keep canonical workflow checks, trust decisions, offline attestation, output custody and the existing signer controls intact. Replay exact routes and moved refs without credentials. Reuse the current bounded-launch witness.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:58:22Z` and the exact landed tree.
