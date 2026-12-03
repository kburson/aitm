---
schema: "aitm.story/v0"
id: 672
title: "[External adapters H06] Bind in-repo Git host implementations to the provider port"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/672"
parent: 642
children: []
blocking: [695]
blocked-by: [645]
created: "2026-12-02T14:37:00Z"
updated: "2026-12-03T10:29:54Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Bind in-repo Git host implementations to the provider port

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/672)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub provider
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Audit implementations and composition of GitHostProvider and ManagedGitHostProvider. Route any in-repo real call through the owning host adapter and retain typed extension dependencies.

Primary locations: packages/aitm-core/src/aitm_core/providers/githost.py, packages/aitm-core/src/aitm_core/providers/managed.py, packages/aitm-core/src/aitm_core/ext/api.py.

## Acceptance

- [ ] Exercise extension/provider selection with fake ports and enforce no direct network call from Core workflows. State external extension evidence limits.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:33:38Z` and the exact landed tree.
