---
schema: "aitm.story/v0"
id: 786
title: "[External adapters C04 prerequisite] Calibrate Windows Git descendant process accounting"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/786"
parent: 642
children: []
blocking: [694]
blocked-by: [752]
created: "2026-12-03T07:28:59Z"
updated: "2026-12-03T07:49:55Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Calibrate Windows Git descendant process accounting

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/786)

Part of #642 and prerequisite for #694. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #752

## Scope

Calibrate a Windows observer scoped to the process tree that it launches for the existing installed-wheel/NTFS witness. Account for Git and Git helper image identities, test phases, rejected starts and late descendants independently of inherited Git tracing. Preserve the unchanged portable contract and avoid administrative or host-wide observation.

## Acceptance

- [ ] Calibrate on Windows with selected Git and an environment-scrubbing child, separate non-Git process, refused execution and late descendant. Identify launches from process images and fail closed on incomplete identity, lifetime or phase evidence.
- [ ] Run the existing exact Windows installed-wheel/NTFS witness under the calibrated observer. Record phase counts, versions and executable identities. Keep #694 thresholds unchanged and output no raw argv or credentials.
- [ ] Verify independently reviewed signed candidate and its exact landed Windows run.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:53:27Z` and the exact landed tree.
