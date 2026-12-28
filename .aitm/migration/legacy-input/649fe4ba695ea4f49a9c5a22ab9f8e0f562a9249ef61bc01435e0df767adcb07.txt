---
schema: "aitm.story/v0"
id: 673
title: "[External adapters H07] Migrate trusted CI base and bootstrap requests"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/673"
parent: 642
children: []
blocking: [675, 677, 770]
blocked-by: [656, 667, 733]
created: "2026-12-02T14:37:01Z"
updated: "2026-12-03T04:58:30Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Migrate trusted CI base and bootstrap requests

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/673)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub and CI trust
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · G09, H01, and the [pinned bootstrap entry point #733](https://github.com/kburson/aitm/issues/733)

## Scope

Replace direct base/selection and bootstrap Git or GitHub calls with supported typed entry points. Wire code plus imports from exact base or independently pinned bootstrap.

Primary locations: .github/workflows/ci.yml, tools/ci/path_map.py.

## Acceptance

- [ ] Prove pre-adapter base rollout, stale/missing/substituted inputs, candidate path injection and exact test-selection attribution.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:02:03Z` and the exact landed tree.
