---
schema: "aitm.story/v0"
id: 1171
title: "[Epic] Deferred M6 hosting, board parity and optional release decision"
kind: epic
state: backlog
issue: https://github.com/kburson/aitm/issues/1171
parent: 1
rank: 500
children: [258, 257, 259, 260, 1241]
blocking: []
blocked-by: []
created: "2026-12-14T04:11:08Z"
updated: "2026-12-17T22:37:05.071Z"
last-branch: planning
estimate: {"agent-hours": 17, "scope": "preliminary deferred subtotal including #1241"}
priority: "P3"
origin: ".aitm/stories/002/247/plan/2026-12-13-local/README.md"
files: {"events":"events.jsonl","design":[],"plan":[],"attachments":[]}
expansions: []
trips: []
---

# Deferred M6 follow-up

Parent #1 · Rank 500

## Deferred by owner · private builds only

Keep this work outside the local and CI completion of #247. No public launch is scheduled. No cloud resource, service account, custom domain or distribution channel is approved by this issue. Recheck master #1 before any release decision.

1. Investigate repository-specific private access. Compare a static browser-only interaction model, a narrow Cloudflare Worker serving a sanitized snapshot behind Access, and the existing GitHub Pages test location. Use synthetic data first. Require a separate audience, cost, rollback and access decision for real data. Preserve any existing Pages content.
2. #258 owns hosted origin and issue-link qualification after #256 and M2 #524. Revisit routing before changing the formal target. #257 and #259 own live board parity after hosting, with #230 and M2 prerequisites for priced Cost. Never infer live parity from CI fixtures.
3. **Last and optional**, #260 owns the separate release decision and public tutorial after all other gates. Private installation and local instructions ship with #247. Review whether public distribution is needed at all, with remaining master milestones and explicit owner authorization. If unnecessary, record that decision and retire the release requirement without publishing.

Retain the original acceptance details in the [M6 decomposition](https://github.com/kburson/aitm/blob/c7608f69cc3ef9aa424a8e7370f5dc1b5a6e0051/.aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md).

[Cloudflare options and conditions for a future synthetic service test](cloudflare.md)

#1241 owns hosted dependency-map qualification after #258 and local #1240. No deployment is authorized.
