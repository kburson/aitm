---
schema: "aitm.story/v0"
id: 679
title: "[External adapters R01] Inject bounded Core child execution into the verification runner"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/679"
parent: 642
children: []
blocking: [680, 681, 682, 683, 684]
blocked-by: [647]
created: "2026-12-02T14:37:04Z"
updated: "2026-12-03T03:53:09Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Inject bounded Core child execution into the verification runner

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/679)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Process
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Define a typed process request and result for selected executable, argv, cwd, environment, streams and exit. Verify wrapper behavior without workflow setup.

Primary locations: packages/aitm-core/src/aitm_core/verification/run.py, packages/aitm-core/tests/integration/test_c35.py.

## Acceptance

- [ ] Run a fixed child proving separate stream bytes, selected environment, timeout and nonzero exit. Replace workflow receipt and decision cases with fakes.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:56:54Z` and the exact landed tree.
