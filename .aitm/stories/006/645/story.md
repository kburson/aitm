---
schema: "aitm.story/v0"
id: 645
title: "[External adapters C02] Guard new raw Git and GitHub call sites"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/645"
parent: 642
children: []
blocking: [647, 648, 652, 653, 654, 655, 656, 667, 672]
blocked-by: [646]
created: "2026-12-02T14:36:44Z"
updated: "2026-12-03T03:01:27Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Guard new raw Git and GitHub call sites

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/645)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C01

## Scope

Add a scoped Python and shell policy check with adapter path/symbol allowlist and exact legacy baseline for Git/gh/HTTP calls.

Primary locations: tools/ci, .github/workflows, tools/board_sync/planning-relay.yml.

## Acceptance

- [ ] Test disguised import aliases and a nested shell call. A moved or new bypass fails, while authorized adapter and runner-bootstrap calls pass.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Pickup](plan/pickup.md) · [Trunk PR #707](https://github.com/kburson/aitm/pull/707).

[Independent review and tree-bound disposition](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:06:45Z` and the exact landed tree.
