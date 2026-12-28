---
schema: "aitm.story/v0"
id: 1387
kind: "story"
issue: "https://github.com/kburson/aitm/issues/1387"
created: "2026-12-21T07:20:57Z"
last-branch: "planning"
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
title: "Bind provider evidence to a verified bill"
state: "backlog"
parent: 1380
rank: 62
children: []
blocked-by: [230, 1331, 1384]
updated: "2026-12-21T07:22:12Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
blocking: [259]
---

# Bind provider evidence to a verified bill

Parent #1380 · Rank 62 within parent · 4 estimated agent-hours · P2

Direct prerequisites — #230, #1331, #1384. Parent admission also applies.

## Acceptance criteria

- [ ] Bind immutable M14 participation and usage receipts to unique actor, model, assignment, attempt and invocation. Reconcile resumed observations, shared reviews, retries, versions, currency, late corrections and unknown quantities.
- [ ] Secure authorized bill evidence at a matching report and usage cutoff. Verify a positive billed example and refusal of mismatched cutoff, partial price or unsupported currency. Keep estimates and provider amounts distinct from verified bills. No exposure of raw receipts or private identities.
- [ ] #257 proves timing independent of pricing. #259 must preserve that timing baseline while qualifying live cost. Both require separate publication authority and sanitized side-by-side verification. A missing bill holds the gate.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)
