---
schema: "aitm.story/v0"
id: 782
title: "[External adapters C04 prerequisite] Qualify Linux observer coverage for real Git helpers"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/782"
parent: 642
children: []
blocking: [694, 802, 836]
blocked-by: [755]
created: "2026-12-03T07:18:32Z"
updated: "2026-12-03T08:01:42Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify Linux observer coverage for real Git helpers

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/782)

Part of #642 and prerequisite for #694. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #755

## Scope

Extend the calibrated Linux process observer to attribute Git's real executable families, including positively identified hardlinked or separately pinned helper programs, across actual Core file-transport witnesses. Preserve fail-closed treatment of unknown executable images, descendant attribution, and containment. Add an explicit trusted checkout import-root selection if the existing helper suites require it. Record normalized evidence without raw process arguments or credentials.

## Acceptance

- [ ] Show exact selected Git executable and helper identities, fixture phase and descendant counts, and a refusal on unclassified or conflicting images.
- [ ] Reproduce the Linux Core observation and leased-push proof on the existing supported runner. Preserve the unchanged native Bubblewrap probe. Record measured counts even when they exceed the #694 policy. Do not increase or reinterpret that policy.
- [ ] Use exact independent review, candidate CI and landed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:01:20Z` and the exact landed tree.
