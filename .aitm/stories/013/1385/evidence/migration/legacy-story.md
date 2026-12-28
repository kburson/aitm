---
schema: "aitm.story/v0"
id: 1385
kind: "story"
issue: "https://github.com/kburson/aitm/issues/1385"
created: "2026-12-21T07:20:55Z"
last-branch: "planning"
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
title: "Publish with a durable receipt journal"
state: "backlog"
parent: 1380
rank: 20
children: []
blocked-by: [1384]
updated: "2026-12-21T07:22:12Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
blocking: [1386]
---

# Publish with a durable receipt journal

Parent #1380 · Rank 20 within parent · 4 estimated agent-hours · P2

Direct prerequisites — #1384. Parent admission also applies.

## Acceptance criteria

- [ ] Implement the missing controlled-host adapter with exclusive authority, preimage, mapping, row, latest pin and durable append-only receipts. Every field edit and its receipt must commit together under compare-and-swap. Refuse ordinary GraphQL mutations lacking this guarantee.
- [ ] Persist intent first, mark pending, apply the owned prefix, set current last. Reject stale pins, competing writers, partial ownership and wrong currency. Readers verify the full receipt chain. Demonstrate isolated success and refusal without live user mutations.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)
