---
schema: "aitm.story/v0"
id: 691
title: "[External adapters D01] Put Core index storage behind a SQLite adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/691"
parent: 642
children: []
blocking: [695, 839]
blocked-by: [647]
created: "2026-12-02T14:37:12Z"
updated: "2026-12-03T10:30:25Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Put Core index storage behind a SQLite adapter

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/691)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Core SQLite
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Expose typed indexed read and checked snapshot replace. Keep freshness/query choice and exact fallback above the adapter.

Primary locations: packages/aitm-core/src/aitm_core/index/schema.py, packages/aitm-core/src/aitm_core/index/build.py, packages/aitm-core/src/aitm_core/index/query.py, packages/aitm-core/tests/integration/test_c18.py.

## Acceptance

- [ ] Retain actual WAL isolation, busy and corrupt/sidecar mapping. Reclassify C18 freshness to fake adapter composition.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:29:57Z` and the exact landed tree.
