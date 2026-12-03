---
schema: "aitm.story/v0"
id: 656
title: "[External adapters G09] Provide a trusted CI Git adapter and switch read-only callers"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/656"
parent: 642
children: []
blocking: [673, 688, 690, 694, 826]
blocked-by: [645]
created: "2026-12-02T14:36:50Z"
updated: "2026-12-03T04:20:23Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Provide a trusted CI Git adapter and switch read-only callers

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/656)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Offer typed trusted pin, tracked-path inventory and checkout identity operations. Land reusable trusted inputs before switching caller setups that load from base.

Primary locations: tools/ci/path_map.py, tools/ci/verify_pr.py, tools/ci/ci_fast_story_shadow.py, tools/ci/file_checks.py.

## Acceptance

- [ ] Pin tracked path bytes and tree, reject a candidate on PATH/PYTHONPATH and preserve selection/signature eligibility. Leave later shell cutover to H07.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:19:34Z` and the exact landed tree.
