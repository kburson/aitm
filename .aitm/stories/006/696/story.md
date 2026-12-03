---
schema: "aitm.story/v0"
id: 696
title: "[External adapters C06] Publish external runtime qualification coverage"
kind: "story"
state: "backlog"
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

## Qualification hold

Closing the qualification matrix requires real evidence from #675 and #676, the approved installed provider-client host when required, and the completed #695 suite reconciliation. Credentialless fixture evidence is available separately. The live slices remain open.
