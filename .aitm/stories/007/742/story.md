---
schema: "aitm.story/v0"
id: 742
title: "[External adapters H11 prerequisite] Land the pinned CI artifact custody entry point"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/742"
parent: 642
children: []
blocking: [677]
blocked-by: [668, 673]
created: "2026-12-03T05:04:24Z"
updated: "2026-12-03T05:40:36Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Land the pinned CI artifact custody entry point

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/742)

Part of #642. Implements the accepted design’s requirement to land trusted adapter dependencies before switching workflow callers. Blocks #677.

**Interface** · GitHub Actions artifact custody
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · #668 and #673

## Scope

Land an independently pinnable entry point for typed Actions artifact metadata and archive, run-attempt and job requests. It must be usable by a checkout-free signing job. Keep workflow adoption and existing signing policy in #677 so that workflow can pin a reviewed revision already on trunk.

## Acceptance

- [ ] Exercise artifact/run substitution, receipt mismatch and missing pin with credentialless evidence fixtures.
- [ ] Preserve the exact artifact, attempt, runner and job bindings expected by current consumers.
- [ ] Pass independent review, exact signed candidate checks and exact landed trunk validation.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:44:37Z` and the exact landed tree.
