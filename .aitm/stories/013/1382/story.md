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
state: "review"
parent: 1171
rank: 52
children: []
blocked-by: [258, 524]
updated: "2026-12-21T08:41:21Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
blocking: [1383]
---

# Publish the approved real Viewer snapshot

Parent #1171 · Rank 52 within parent · 4 estimated agent-hours · P2

Direct prerequisites — #258, #524. Parent admission also applies.

## Acceptance criteria

#524 delivered the M2 GitHub provider and authoritative issuer and issue URL formatter required for real links. Verify that provider identity and the selected repository namespace before using its formatter. #524 grants no publication permission.

- [x] Bind explicit owner approval to audience, exact public issue and field list, M2 destination authority, allowed origin and route, UTC source cutoff, release digest and rollback owner. No approval is implied. Require separate routing review for a restricted audience and an M6 scope change for another formal public target.
- [x] Use the installed provider and approved source. Reject foreign links, extra fields and private data in HTML, JSON, manifests, diagnostics and alternate assets. No credentials, metrics, discussion transcripts or raw receipts. Preserve coverage and the private local fallback.
- [x] Compare authenticated artifact and permission evidence with independent anonymous HTTPS browser readback of origin, pin, digest, links and alternate routes. A restricted route instead requires authenticated positive and negative readback. Stop on drift.

Retain the [original #258 acceptance](https://github.com/kburson/aitm/blob/eed2a042cc142e8a4b8707a8cf192bec1d20864f/.aitm/stories/002/258/story.md). No real publication follows from this plan.

At initial planning there was no activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)

## Refinement · 21 December 2026

This story owns a bounded read-only release, independent permission and artifact readback, and local continuity. The proposed scope is one public epic and one selected direct child. The private review package holds exact data, links, cutoff and hashes. No automatic inclusion of other children. Approval was pending at refinement. No change to the live synthetic route, repo visibility, Pages permissions or private installation.

The earlier [design and order review](../../000/1/plan/reviews/2026-12-21-viewer-delivery.md) applies. Both direct prerequisites are complete. The native sweep admission check found no hold. Retain the four agent-hour estimate, recheck the public link authority and split any larger work before development. #1383 owns changed-snapshot recovery and #1241 owns dependency maps. Neither is admitted by this refinement.

## Owner checkpoint

[Private proposal status](plan/checkpoint.md) · [JIT review record](plan/reviews/proposal.md). The owner approved the proposed records and fields. [Provider PR #1389](https://github.com/kburson/aitm/pull/1389) merged. [Local verification](retro/provider.md) passed. The owner approved the exact verified candidate for Pages and rollback. See the release checklist.


[Hosted qualification and signed delivery](retro/release.md) · [Release PR #1390](https://github.com/kburson/aitm/pull/1390)

## Agent Cost

Partial coverage. Grok receipts report uncached input separately, and total tokens equal cached input plus new input plus output. Output includes reasoning. No reliable Codex turn split, implementation clock or verified billed cost is available. The subtotal covers only the listed review turns. Do not add the individual review records again.

| Agent activity | Cached input tokens | New input tokens | Output tokens | Provider-reported USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex · delivery turns | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · Proposal 1 | 9728 | 11305 | 3608 | 0.01670148 | Unknown |
| Grok 4.7 · Proposal 2 | 9728 | 11506 | 5615 | 0.02093244 | Unknown |
| Grok 4.7 · Proposal 3 | 1536 | 20280 | 4048 | 0.02230944 | Unknown |
| Grok 4.7 · Proposal 4 | 1152 | 20787 | 5059 | 0.02465136 | Unknown |
| Grok 4.7 · Proposal 5 | 8192 | 13920 | 5775 | 0.02263924 | Unknown |
| Grok 4.7 · Provider plan 1 | 1664 | 19320 | 4651 | 0.02290852 | Unknown |
| Grok 4.7 · Provider plan 2 | 1152 | 19979 | 3712 | 0.02135404 | Unknown |
| Grok 4.7 · Provider plan 3 | 2304 | 18898 | 4323 | 0.02206124 | Unknown |
| Grok 4.7 · Provider SAR/XPR | 1152 | 25299 | 7002 | 0.03168324 | Unknown |
| Grok 4.7 · Release plan 1 | 0 | 20919 | 3929 | 0.02224008 | Unknown |
| Grok 4.7 · Release plan 2 | 9728 | 11251 | 8533 | 0.02671176 | Unknown |
| Grok 4.7 · Release plan 3 | 9728 | 11444 | 5606 | 0.02087192 | Unknown |
| Grok 4.7 · Release plan 4 | 1152 | 20257 | 8809 | 0.03194096 | Unknown |
| Grok 4.7 · Release plan 5 | 1152 | 20395 | 6507 | 0.02733872 | Unknown |
| Grok 4.7 · Release SAR/XPR | 9728 | 25022 | 17798 | 0.05497664 | Unknown |
| Known review subtotal | 68096 | 270582 | 94975 | 0.38932108 | Unknown |
