---
schema: "aitm.story/v0"
id: 1239
title: "[Core] Supply the private dependency-map export required by the local viewer"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1239"
parent: 1
rank: 330
children: []
blocking: [1240]
created: "2026-12-17T22:35:09Z"
updated: "2026-12-17T22:37:05.071Z"
estimate: {"agent-hours": 3.75, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/002/264/plan/viewer-pickup.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Core] Supply the private dependency-map export required by the local viewer

Follow-up to #264 · Parent #1 · P3 · Rank 330 · M · Preliminary 3.75 implementation agent-hours. #72 and #250 are delivered. Refine with the Core export owner before coding.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)

## Acceptance

- [ ] Agree and review a versioned private Core export contract with the viewer owner. Preserve existing consumers. Bind repository, source commit and tree, lifecycle provenance and cutoff, permitted identities, titles, fields and visibility profile digest.
- [ ] Provide admitted containment, authoritative direct blockers, independent reverse hints, directional coverage and safe unresolved-record information. Withhold unavailable data without leaking excluded identities, counts, links or diagnostics.
- [ ] Reproduce the two-story case in the pickup findings. Removing a reverse hint must leave the declared edge intact. Distinguish incomplete zero known links from verified empty. Check missing required data, profile mismatch, hidden intermediates and stale source identity.
- [ ] Qualify a private installed artifact and matching schema against the shared D2 cases. Record version, digest, compatibility and evidence for the viewer. No hosting or public release.
