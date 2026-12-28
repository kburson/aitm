---
schema: "aitm.story/v0"
id: 653
title: "[External adapters G06] Route Usage receipt publication through typed Git operations"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/653"
parent: 642
children: []
blocking: [694, 837]
blocked-by: [645]
created: "2026-12-02T14:36:48Z"
updated: "2026-12-03T07:14:08Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage receipt publication through typed Git operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/653)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Own literal endpoint selection, exact read, staged commit and lease/readback in a configurable Usage publisher. Retain source and receipt policy in the caller.

Primary locations: packages/aitm-usage/src/aitm_usage/effort/session_publication.py.

## Acceptance

- [ ] Stub file, HTTPS and SSH argv, errors and readback. Qualify file transport with a bounded adapter witness or existing shared implementation proof. Record untested network transports explicitly.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:13:45Z` and the exact landed tree.
