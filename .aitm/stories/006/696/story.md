---
schema: "aitm.story/v0"
id: 696
title: "[External adapters C06] Publish external runtime qualification coverage"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/696"
parent: 642
children: []
blocking: []
blocked-by: [675, 676, 689, 695]
created: "2026-12-02T14:37:15Z"
updated: "2026-12-02T14:39:48Z"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Publish external runtime qualification coverage

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/696)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 2.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H09, H10, R11, C05

## Scope

Publish exact supported runtime, transport and host evidence by adapter operation, including clearly marked fixture-only capabilities.

Primary locations: docs/platform-requirements.md, docs/ci.md.

## Acceptance

- [ ] Verify authenticated GitHub evidence and host CI receipts. Scheduled/live authorization belongs to its approved target. This completion story remains blocked while required live evidence is missing.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

## Readiness

The live [REST](../675/plan/rest-final-qualification.md) and [GraphQL](../676/plan/graphql-same-account-evidence.md) probes passed under the existing account. GraphQL #676 and the provider-client witness #689 are Done. REST #675 passed independent review, signed candidate CI and exact trunk CI and is Done. The shared disposable GitHub fixture has been deleted and both sanitized receipts remain available. Suite reconciliation #695 and the C04 Git process qualification #694 are Done. The accepted live REST and GraphQL receipts and the existing host CI receipts satisfy the evidence prerequisites.

[Deferred platform validation and receipt policy](../694/plan/deferred-platform-validation.md).
