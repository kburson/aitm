---
schema: "aitm.story/v0"
id: 664
title: "[External adapters F08] Qualify planned portable filesystem behavior on Windows"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/664"
parent: 642
children: []
blocking: [695]
blocked-by: [658, 661, 752]
created: "2026-12-02T14:36:55Z"
updated: "2026-12-03T05:52:29Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify planned portable filesystem behavior on Windows

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/664)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Windows filesystem
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · F01, F05

## Scope

Add capability-selected portable filesystem contracts for the supported installed effort CLI path. Native custody and watch capability remain explicitly unavailable where unsupported.

Primary locations: docs/platform-requirements.md, .github/workflows/effort-windows.yml, packages/aitm-usage/tests/test_effort_pinned_report.py.

## Acceptance

- [ ] Run on Windows with NTFS case/byte expectations, no weakened safe-IO guarantees, and exact LF byte output through the installed command.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:57:50Z` and the exact landed tree.
