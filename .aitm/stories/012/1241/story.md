---
schema: "aitm.story/v0"
id: 1241
title: "[Viewer] Qualify hosted dependency maps after local delivery and route approval"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1241"
parent: 1171
children: []
blocking: []
created: "2026-12-17T22:35:26Z"
updated: "2026-12-17T22:37:05.071Z"
estimate: {"agent-hours": 3.0, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/002/264/plan/viewer-pickup.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [258, 1240]
last-branch: "planning"
---

# [Viewer] Qualify hosted dependency maps after local delivery and route approval

Owner-approved transfer of D8 from #264 under #1171. P3 · Rank 140.8 · M · Preliminary 3 implementation agent-hours. Blocked by #1240 and #258. Hosting remains deferred.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)

## Acceptance

- [ ] Confirm the authorized route and audience, M2 issue-link contract, field approvals and exact release identity for the local add-on. This issue grants no publication or access authorization.
- [ ] Qualify synthetic inputs first. Verify graph, details, counts, audit, diagnostics, links and metadata disclose no excluded data. Exercise failed and superseded refreshes after audience changes.
- [ ] After explicit hosting authorization, add the D8 hosted test and verify origin, source pin, freshness and links in a browser. Retain a prior release only while authorized. Record artifact and publication readback, CI, review and signoff. Local evidence alone cannot close this issue.
