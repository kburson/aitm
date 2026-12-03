---
schema: "aitm.story/v0"
id: 684
title: "[External adapters R06] Qualify the Bubblewrap lane adapter directly"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/684"
parent: 642
children: []
blocking: [695]
blocked-by: [679]
created: "2026-12-02T14:37:08Z"
updated: "2026-12-03T04:40:55Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify the Bubblewrap lane adapter directly

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/684)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Linux containment
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · R01

## Scope

Use LinuxLane with explicit resources. Provide a required native job that fails when its helper is unavailable.

Primary locations: packages/aitm-core/src/aitm_core/verification/containment_linux.py, packages/aitm-core/tests/integration/test_c37.py, .github/workflows/core-ci.yml.

## Acceptance

- [ ] Prove actual namespace separation, protected source/runtime, scratch and descendant limits. Keep unsupported cases and doctor policy local.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:45:51Z` and the exact landed tree.
