---
schema: "aitm.story/v0"
id: 692
title: "[External adapters D02] Put ledger opening and transaction semantics behind SQLite storage"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/692"
parent: 642
children: []
blocking: [693, 695]
blocked-by: [647, 661]
created: "2026-12-02T14:37:13Z"
updated: "2026-12-03T05:46:59Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Put ledger opening and transaction semantics behind SQLite storage

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/692)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Usage SQLite
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03, F05

## Scope

Own read-only modes, PRAGMAs, transactions and mapped errors in typed ledger storage. Keep business settlement and replay outside.

Primary locations: packages/aitm-usage/src/aitm_usage/ledger.py, packages/aitm-usage/tests/test_ledger.py, packages/aitm-usage/tests/test_effort_store.py.

## Acceptance

- [ ] Use two real connections or processes for contention and atomic rollback. Assert business settlement via fakes and keep native file custody in its own proof.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:51:08Z` and the exact landed tree.
