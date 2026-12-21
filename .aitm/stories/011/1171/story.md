---
schema: "aitm.story/v0"
id: 1171
title: "[Epic] Deferred M6 hosting, board parity and optional release decision"
kind: epic
state: refine
issue: https://github.com/kburson/aitm/issues/1171
parent: 1
rank: 345
children: [258, 257, 259, 260, 1241]
blocking: []
blocked-by: []
created: "2026-12-14T04:11:08Z"
updated: "2026-12-21T07:03:44Z"
last-branch: planning
estimate: {"agent-hours": 17, "scope": "preliminary deferred subtotal including #1241"}
priority: "P3"
origin: ".aitm/stories/002/247/plan/2026-12-13-local/README.md"
files: {"events":"events.jsonl","design":[],"plan":[],"attachments":[]}
expansions: []
trips: []
---

# Deferred M6 follow-up

Parent #1 · Rank 345 · Refine

## Current scope · 2026-12-21 UTC

The owner prioritized reconciliation of this epic after #1240 and before #1260. Child ranks apply within #1171. Project 24 had a Replaced disposition without a successor. The issue remained open with all five children. Cleared that field and verified the issue and project independently. The original 17 agent-hour subtotal remains preliminary. Re-estimate after resolving the measurement and publication requirements.

#258 has a verified synthetic checkpoint. [Preview links](https://github.com/kburson/aitm/pull/1378) and [synthetic Pages](https://github.com/kburson/aitm/pull/1379) merged. [Two deployments](https://github.com/kburson/aitm/actions/runs/50744578279) served identical synthetic Viewer bytes and preserved coverage. Real data, changed-snapshot recovery, hosted graph and package release remain outside that evidence. No historical transitions or delivery time inferred.

### Readiness before development

- #258 requires separate approval of the real scope and proof of refresh and recovery. #1241 also needs approved graph fields, hosted tests and source readback.
- #257 and #259 require live timing and cost parity. [#1199](../../012/1210/plan/live.md) proved private reconciliation. Its in-memory board cannot establish hosted parity. The [#1208 contract](../../012/1208/plan/projection.md) requires a controlled destination with atomic measurement and receipt changes, independent readback and recovery. The existing GraphQL adapter cannot perform that operation.
- Project 24 has four of thirteen named measurement fields. Missing are Estimate basis, Metrics state, Report revision, Actual basis, Agent Effort, Agent Effort coverage, Agent Effort basis, Cost coverage and Cost basis. Adding fields alone cannot supply the write guarantee. #259 also needs authorized equal-cutoff verified billing evidence. Preserve blanks and distinguish estimates from bills.
- Assess #1313 projection and #1334 provider evidence contracts before deciding whether to implement prerequisites here or sequence parity later. Neither currently promises full live metrics parity. #523 uses qualified effort as input. No automatic dependency on the estimator. Resolve the target, authority and privacy of any published measurements first.
- #260 remains an optional final decision after the other acceptance gates, regardless of its earlier numeric child rank. No distribution grant.

The following original deferral records the historical scope before the synthetic pilot.

## Deferred by owner · private builds only

Keep this work outside the local and CI completion of #247. No public launch is scheduled. No cloud resource, service account, custom domain or distribution channel is approved by this issue. Recheck master #1 before any release decision.

1. Investigate repository-specific private access. Compare a static browser-only interaction model, a narrow Cloudflare Worker serving a sanitized snapshot behind Access, and the existing GitHub Pages test location. Use synthetic data first. Require a separate audience, cost, rollback and access decision for real data. Preserve any existing Pages content.
2. #258 owns hosted origin and issue-link qualification after #256 and M2 #524. Revisit routing before changing the formal target. #257 and #259 own live board parity after hosting, with #230 and M2 prerequisites for priced Cost. Never infer live parity from CI fixtures.
3. **Last and optional**, #260 owns the separate release decision and public tutorial after all other gates. Private installation and local instructions ship with #247. Review whether public distribution is needed at all, with remaining master milestones and explicit owner authorization. If unnecessary, record that decision and retire the release requirement without publishing.

Retain the original acceptance details in the [M6 decomposition](https://github.com/kburson/aitm/blob/c7608f69cc3ef9aa424a8e7370f5dc1b5a6e0051/.aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md).

[Cloudflare options and conditions for a future synthetic service test](cloudflare.md)

#1241 owns hosted dependency-map qualification after #258 and local #1240. No deployment is authorized.
