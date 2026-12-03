---
schema: "aitm.story/v0"
id: 733
title: "[External adapters H07 prerequisite] Land the pinned CI bootstrap entry point"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/733"
parent: 642
children: []
blocking: [673]
blocked-by: [656, 667]
created: "2026-12-03T04:32:51Z"
updated: "2026-12-03T04:48:07Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Land the pinned CI bootstrap entry point

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/733)

Part of #642. Implements the accepted design’s requirement to land trusted adapter dependencies before switching workflow callers. This is a prerequisite for #673.

**Interface** · Git and GitHub CI bootstrap
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · #656 and #667

## Scope

Provide an isolated entry point that resolves exact base and tested merge inputs through the existing trusted Git adapter and retrieves the historical observer and policy through the GitHub adapter. Bind Git objects, parent order and bootstrap digests. Keep workflow call sites in #673 so they can point to an independently reviewed revision already on trunk.

## Acceptance

- [ ] Cover missing, stale and substituted inputs with fakes and exercise exact Git object reads through the existing native contract.
- [ ] Preserve selection and observer receipt formats. Prepare the isolated entry point for the pinned workflow used by #673.
- [ ] Pass independent source review, signed exact-candidate CI and exact landed trunk validation.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:52:03Z` and the exact landed tree.
