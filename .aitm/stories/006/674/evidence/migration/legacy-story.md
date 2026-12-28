---
schema: "aitm.story/v0"
id: 674
title: "[External adapters H08] Retain a focused pinned offline gh attestation check"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/674"
parent: 642
children: []
blocking: [695, 796]
blocked-by: [667]
created: "2026-12-02T14:37:01Z"
updated: "2026-12-03T08:23:10Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Retain a focused pinned offline gh attestation check

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/674)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub CLI attestation
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H01

## Scope

Separate the attestation operation from GitHub REST and AITM evidence-policy selection.

Primary locations: tools/ci/verify_pr.py, tools/ci/tests/test_verify_pr.py, tools/ci/tests/fixtures/verify-pr.

## Acceptance

- [ ] Call actual pinned gh with the signed offline fixture, trusted root, expected claim and one negative subject. Exercise other evidence decisions with fixtures.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:22:51Z` and the exact landed tree.
