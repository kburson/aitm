---
schema: "aitm.story/v0"
id: 780
title: "[External adapters F09 follow-up] Route Usage snapshot export custody through the filesystem adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/780"
parent: 642
children: []
blocking: [695, 818]
blocked-by: [666]
created: "2026-12-03T07:08:53Z"
updated: "2026-12-03T10:24:51Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage snapshot export custody through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/780)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #666

## Scope

Move snapshot output and readback, staging directory and durable output publication in Usage export behind the selected filesystem adapter. Preserve private modes, no-follow identity and hash checks, exact bytes, and failed publication cleanup. Retain minimal native proof and use fakes for export policy.

## Acceptance

- [ ] Retire the exact legacy calls in this scope and preserve existing caller and refusal behavior.
- [ ] Demonstrate the external operation through the production adapter, with named fake successors for any moved workflow assertions.
- [ ] Independently review the exact candidate and verify hosted CI and the landed trunk revision.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:24:28Z` and the exact landed tree.
