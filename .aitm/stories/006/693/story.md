---
schema: "aitm.story/v0"
id: 693
title: "[External adapters D03] Keep real SQLite journal compatibility and rebuild proofs"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/693"
parent: 642
children: []
blocking: [695, 779, 811]
blocked-by: [692]
created: "2026-12-02T14:37:14Z"
updated: "2026-12-03T08:13:32Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Keep real SQLite journal compatibility and rebuild proofs

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/693)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Usage SQLite
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · D02

## Scope

Select typed migration and backup operations without leaking sqlite connections to scheduler workflows.

Primary locations: packages/aitm-usage/src/aitm_usage/_monitor_journal_store.py, packages/aitm-usage/tests/test_monitor_journal_store.py, packages/aitm-usage/tests/test_monitor_ledger_version.py.

## Acceptance

- [ ] Use actual old schema databases for pinned migration checks and interrupted DDL rollback. Move replay, dispatch and receipt selection to fake storage.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:26:09Z` and the exact landed tree.
