---
schema: "aitm.story/v0"
id: 680
title: "[External adapters R02] Qualify real Git hook invocation and chaining"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/680"
parent: 642
children: []
blocking: [694, 695]
blocked-by: [648, 662, 679]
created: "2026-12-02T14:37:05Z"
updated: "2026-12-03T06:56:03Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify real Git hook invocation and chaining

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/680)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git hook and shell
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · G01, F04, R01

## Scope

Route the configured shell execution through an explicit hook runner and test it through production Git operations.

Primary locations: packages/aitm-core/src/aitm_core/setup/hooks.py, packages/aitm-core/tests/integration/test_c12.py.

## Acceptance

- [ ] Use real Git to discover and launch a configured hook and pass args, stdin and exit status to the chained hook. Charge all starts to Git budget. Move init/doctor policy assertions to units.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:00:54Z` and the exact landed tree.
