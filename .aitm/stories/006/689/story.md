---
schema: "aitm.story/v0"
id: 689
title: "[External adapters R11] Bind installed client callbacks to explicit qualification"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/689"
parent: 642
children: []
blocking: [695, 696, 757, 812]
blocked-by: [685, 686, 687]
created: "2026-12-02T14:37:11Z"
updated: "2026-12-03T06:43:51Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Bind installed client callbacks to explicit qualification

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/689)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · External CLI callbacks
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · R07, R08, R09

## Scope

Route live client launch and callback boundaries through selected typed production adapters. Keep parser and replay fixtures in normal CI.

Primary locations: packages/aitm-usage/src/aitm_usage/sources, packages/aitm-usage/src/aitm_usage/effort/adapters, packages/aitm-usage/src/aitm_usage/_isolated_qualification.py.

## Acceptance

- [ ] Execute changed supported client witnesses only on approved isolated hosts with cleanup. Record installed model/client evidence separately from supplied fixtures and report unavailable clients.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Live client checks require the approved client host and explicit credential isolation. Preserve fixture-only status where the supported live environment is unavailable.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:43:23Z` and the exact landed tree.
