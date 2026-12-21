---
schema: "aitm.story/v0"
id: 1382
kind: "story"
issue: "https://github.com/kburson/aitm/issues/1382"
created: "2026-12-21T07:20:52Z"
last-branch: "planning"
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/checkpoint.md", "plan/provider.md", "plan/release.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
title: "Publish the approved real Viewer snapshot"
state: "develop"
parent: 1171
rank: 52
children: []
blocked-by: [258, 524]
updated: "2026-12-21T08:25:28Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
blocking: [1383]
---

# Publish the approved real Viewer snapshot

Parent #1171 · Rank 52 within parent · 4 estimated agent-hours · P2

Direct prerequisites — #258, #524. Parent admission also applies.

## Acceptance criteria

#524 delivered the M2 GitHub provider and authoritative issuer and issue URL formatter required for real links. Verify that provider identity and the selected repository namespace before using its formatter. #524 grants no publication permission.

- [ ] Bind explicit owner approval to audience, exact public issue and field list, M2 destination authority, allowed origin and route, UTC source cutoff, release digest and rollback owner. No approval is implied. Require separate routing review for a restricted audience and an M6 scope change for another formal public target.
- [ ] Use the installed provider and approved source. Reject foreign links, extra fields and private data in HTML, JSON, manifests, diagnostics and alternate assets. No credentials, metrics, discussion transcripts or raw receipts. Preserve coverage and the private local fallback.
- [ ] Compare authenticated artifact and permission evidence with independent anonymous HTTPS browser readback of origin, pin, digest, links and alternate routes. A restricted route instead requires authenticated positive and negative readback. Stop on drift.

Retain the [original #258 acceptance](https://github.com/kburson/aitm/blob/eed2a042cc142e8a4b8707a8cf192bec1d20864f/.aitm/stories/002/258/story.md). No real publication follows from this plan.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)

## Refinement · 21 December 2026

This story owns a bounded read-only release, independent permission and artifact readback, and local continuity. The proposed scope is one public epic and one selected direct child. The private review package holds exact data, links, cutoff and hashes. No automatic inclusion of other children. Explicit approval is pending. No change to the live synthetic route, repo visibility, Pages permissions or private installation.

The earlier [design and order review](../../000/1/plan/reviews/2026-12-21-viewer-delivery.md) applies. Both direct prerequisites are complete. The native sweep admission check found no hold. Retain the four agent-hour estimate, recheck the public link authority and split any larger work before development. #1383 owns changed-snapshot recovery and #1241 owns dependency maps. Neither is admitted by this refinement.

## Owner checkpoint

[Private proposal status](plan/checkpoint.md) · [JIT review record](plan/reviews/proposal.md). The owner approved the proposed records and fields. [Provider PR #1389](https://github.com/kburson/aitm/pull/1389) merged. [Local verification](retro/provider.md) passed. The owner approved the exact verified candidate for Pages and rollback. See the release checklist.
