---
schema: "aitm.story/v0"
id: 849
title: "[External adapters R10 signature runtime follow-up] Select the native SSH signature verifier for CI shadow admission"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/849"
parent: 695
children: []
blocking: [695]
blocked-by: [688]
created: "2026-12-03T13:38:20Z"
updated: "2026-12-03T14:23:28Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select the native SSH signature verifier for CI shadow admission

Sub-issue of #695 within #642. Depends on #688. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route the exact detached SSH signature verification and its private staging through the selected adapter. Preserve the trusted principal, signer and namespace, exact payload and signature bytes, and fail-closed AITM decision. Reuse the existing native signature test for the adapter and fake the admission policy at its verification boundary.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:26:43Z` and the exact landed tree.
