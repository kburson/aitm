---
schema: "aitm.story/v0"
id: 769
title: "[External adapters F09 follow-up] Route Usage scope receipt custody through the filesystem adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/769"
parent: 642
children: []
blocking: [695, 783, 784]
blocked-by: [661, 666]
created: "2026-12-03T06:52:50Z"
updated: "2026-12-03T07:27:46Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage scope receipt custody through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/769)

Part of #642. C05 source reconciliation identified remaining raw filesystem operations in Usage `scopes.py` after the private-host and atomic-publication deliveries.

**Interface** · Usage scope command and receipt filesystem
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #661 host filesystem and #666 atomic publication
**Blocks** · #695 topology reconciliation

- [ ] Put the scoped pinned-directory read, stage, publication, receipt removal and enumeration in `scopes.py` behind the selected private filesystem adapter. Keep command admission, byte validation, ordering and acknowledgments as application decisions. Preserve exact prior receipt bytes, link/mode checks, conflict and replay behavior, interrupted staging, and ownership of unrelated files.
- [ ] Reuse native atomic publication evidence where equivalent. Add one focused actual filesystem contract only for a materially uncovered scope receipt guarantee. Preserve credentialless policy successors for exact bytes, stale and competing publication, and cleanup.
- [ ] Retire exact owned guard rows and run focused, signed candidate and landed trunk checks.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:31:43Z` and the exact landed tree.
