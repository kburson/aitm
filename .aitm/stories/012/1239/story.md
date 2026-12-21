---
schema: "aitm.story/v0"
id: 1239
title: "[Core] Supply the private dependency-map export required by the local viewer"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1239"
parent: 1
rank: 330
children: []
blocking: [1240]
created: "2026-12-17T22:35:09Z"
updated: "2026-12-21T03:25:23Z"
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

- [x] Agree and review a versioned private Core export contract with the viewer owner. Preserve existing consumers. Bind repository, source commit and tree, lifecycle provenance and cutoff, permitted identities, titles, fields and visibility profile digest.
- [x] Provide admitted containment, authoritative direct blockers, independent reverse hints, directional coverage and safe unresolved-record information. Withhold unavailable data without leaking excluded identities, counts, links or diagnostics.
- [x] Reproduce the two-story case in the pickup findings. Removing a reverse hint must leave the declared edge intact. Distinguish incomplete zero known links from verified empty. Check missing required data, profile mismatch, hidden intermediates and stale source identity.
- [x] Qualify a private installed artifact and matching schema against the shared D2 cases. Record version, digest, compatibility and evidence for the viewer. No hosting or public release.

Delivered by [PR #1371](https://github.com/kburson/aitm/pull/1371) at e7423ac8712555a33785e199267167f8e95bad4e. [Private qualification and Viewer handoff](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1239/retro/qualification.md). Actual 0.4953 hours is partial and includes waits. #1240 remains separate.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex and branch reviewer | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · Contract | 8,832 | 13,785 | 6,122 | 0.02336412 | Unknown |
| Grok 4.7 · Revision | 8,832 | 12,242 | 2,844 | 0.01562776 | Unknown |
| Grok 4.7 · SAR and XPR | 8,832 | 20,789 | 15,052 | 0.04634404 | Unknown |

Reported review usage only. Unattributed usage and billed totals remain unknown.
