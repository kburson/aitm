---
schema: "aitm.story/v0"
id: 770
title: "[External adapters H07 follow-up] Route signed CI candidate Git facts through the trusted adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/770"
parent: 642
children: []
blocking: [695]
blocked-by: [673, 677]
created: "2026-12-03T06:56:30Z"
updated: "2026-12-03T07:39:33Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route signed CI candidate Git facts through the trusted adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/770)

Part of #642. C05 source reconciliation found the signed CI collector still performs seven direct shell Git reads for the tested tree and control identities after the trusted bootstrap cutover.

**Interface** · Trusted CI Git candidate facts
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #673 trusted bootstrap and #677 artifact custody
**Blocks** · #695 topology reconciliation

- [ ] Route the collector's exact tested tree and six control blob identities through a typed selected TrustedGit operation. Bind the source to the required merge SHA, exact regular paths and approved trusted bootstrap authority.
- [ ] Preserve the signed subject schema, control provenance, receipt and signer workflow, checkout and external permissions. Keep workflow policy as credentialless fixtures and use a bounded offline repository witness for the new contract only where needed.
- [ ] Retire the exact seven owned shell Git fingerprints. Run focused, signed exact candidate and exact landed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:43:20Z` and the exact landed tree.
