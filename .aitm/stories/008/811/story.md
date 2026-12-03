---
schema: "aitm.story/v0"
id: 811
title: "[External adapters R11 journal follow-up] Separate paired journal restart policy from native transcript custody"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/811"
parent: 642
children: []
blocking: [695]
blocked-by: [757, 778, 693]
created: "2026-12-03T10:32:23Z"
updated: "2026-12-03T10:44:11Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Separate paired journal restart policy from native transcript custody

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/811)

Part of #642. Blocks #695. Estimated active effort **4 hours**. Dependencies #757 #778 #693. Deliver independently to `trunk`.

Preserve the stable paired journal restart test ID and its intentional final-authority refusal, committed-prefix and next-turn resumption assertions. Drive routing and restart policy with deterministic source and storage fakes. Keep the existing native transcript append, prefix, descriptor and link refusal proofs and the real SQLite migration and reopen witnesses. Diagnose the reproduced ancestor-metadata dependence without weakening the production freshness or refusal contract.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/ae76528e33931165f743105c36c4ff387ca8893c/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:47:34Z` and the exact landed tree.
