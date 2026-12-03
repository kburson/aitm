---
schema: "aitm.story/v0"
id: 686
title: "[External adapters R09] Separate Usage launcher and service host qualification"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/686"
parent: 642
children: []
blocking: [689, 695]
blocked-by: [685, 687]
created: "2026-12-02T14:37:09Z"
updated: "2026-12-03T06:16:42Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Separate Usage launcher and service host qualification

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/686)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Usage launcher
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · R07, R08

## Scope

Route installed launchd and portable supervisor commands through selected adapters while retaining privilege and custody.

Primary locations: packages/aitm-usage/src/aitm_usage/install.py, packages/aitm-usage/src/aitm_usage/supervisor.py, packages/aitm-usage/tests/test_install.py, packages/aitm-usage/tests/test_service_process.py.

## Acceptance

- [ ] Keep one real launcher and teardown check per supported backend in an isolated disposable scope. Verify no owned process or registration remains.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:20:27Z` and the exact landed tree.
