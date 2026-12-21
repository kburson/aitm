---
schema: "aitm.story/v0"
id: 1383
kind: "story"
issue: "https://github.com/kburson/aitm/issues/1383"
created: "2026-12-21T07:20:53Z"
last-branch: "planning"
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/hosted.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
title: "Qualify hosted refresh and recovery"
state: "develop"
parent: 1171
rank: 55
children: []
blocked-by: [1382]
updated: "2026-12-21T15:03:06Z"
estimate: {"agent-hours": 3.5, "size": "M", "scope": "preliminary implementation"}
blocking: [257, 259, 1241]
---

# Qualify hosted refresh and recovery

Parent #1171 · Rank 55 within parent · 3.5 estimated agent-hours · P2

Direct prerequisites — #1382. Parent admission also applies.

## Acceptance criteria

- [ ] Exercise approved manual dispatch with two distinct authorized snapshots. Verify changed pin and digest, UTC cutoff and stale indication, coverage and local continuity. Independently check direct and alternate paths and cached responses.
- [ ] Fail a refresh, supersede another, recover after interruption and prove last-good readback only while still authorized. On narrowing or revocation withdraw ineligible artifacts and pointers and verify origin behavior. Public copies cannot be recalled. No restoration of revoked data.
- [ ] Retain deployment, readback and recovery evidence with source and artifact identities. #1241 then repeats its D8 controls on the approved route, synthetic first, with separate approval for graph fields and hosted release. Preserve the complete #1241 acceptance including indirect disclosure, audience change and failed refresh tests.

Retain the [original #258 acceptance](https://github.com/kburson/aitm/blob/eed2a042cc142e8a4b8707a8cf192bec1d20864f/.aitm/stories/002/258/story.md). No real publication follows from this plan.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)

## Refinement · 2026-12-21

#1171 Dev, first eligible product epic at rank 345. This is its next open child at rank 55. #1382 is closed and its hosted snapshot is the reference. No active blocker. Native admission clear. The owner requested local qualification before publication. Retain all hosted acceptance criteria. Scope a second private pin of the same selection and test both authorized fallback and withdrawal. A release decision, hosted implementation and independent live verification are still required. No work on #1241.

Retain 3.5 estimated agent-hours pending the local checkpoint. Codex owns implementation and eventual closure. No live dispatch, publication, PR or credential changes during this stage.

## Local checkpoint

Private rehearsal passed for changed snapshots, failure, supersession, restart, withdrawal, cache revalidation, coverage and local fallback. Fresh cached copies may outlive origin withdrawal. Hosted acceptance remains open. Hold in Dev pending the owner decision. No publication.

## Hosted checkpoint

The owner approved publication of the exact locally verified candidate and the hosted refresh and recovery tests. The local hold above records the prior checkpoint. No expansion of the dataset, fields, audience or route. Review dispatch, recovery and withdrawal before development. Codex owns delivery and closure.

[Hosted delivery checklist](plan/delivery-checklist.md)
