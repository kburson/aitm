---
schema: "aitm.story/v0"
id: 677
title: "[External adapters H11] Migrate artifact custody and checkout-free signer API requests"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/677"
parent: 642
children: []
blocking: [695, 770]
blocked-by: [668, 673, 742]
created: "2026-12-02T14:37:03Z"
updated: "2026-12-03T06:10:01Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Migrate artifact custody and checkout-free signer API requests

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/677)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub Actions trust
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H07, H02, and the [pinned artifact custody entry point #742](https://github.com/kburson/aitm/issues/742)

## Scope

Route the remaining Actions artifact, attempt and job reads through typed entry points and preserve checkout-free signing.

Primary locations: .github/workflows/ci.yml, tools/ci/verify_pr.py.

## Acceptance

- [ ] Use fixture runs with substituted artifact, run mismatch and lost pin. Verify signer runs only the independently pinned trusted entry point.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:09:31Z` and the exact landed tree.
