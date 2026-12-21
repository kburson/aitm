---
schema: "aitm.story/v0"
id: 1386
kind: "story"
issue: "https://github.com/kburson/aitm/issues/1386"
created: "2026-12-21T07:20:56Z"
last-branch: "planning"
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
title: "Verify recovery and independent observation"
state: "backlog"
parent: 1380
rank: 30
children: []
blocked-by: [1385]
updated: "2026-12-21T07:22:12Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
blocking: [257, 259]
---

# Verify recovery and independent observation

Parent #1380 · Rank 30 within parent · 4 estimated agent-hours · P2

Direct prerequisites — #1385. Parent admission also applies.

## Acceptance criteria

- [ ] Interrupt each publication boundary, lose responses and restart. Resume idempotently or reverse only the owned prefix. Preserve the original estimate pair, journal and authority. A newer pin stops old forward replay.
- [ ] Verify authorized live readback through an independent channel, including partial, stale and rollback cases. Demonstrate the hosted Viewer rejects incoherent combinations. Retain sanitized receipts and drift reports. No in-memory-only signoff.

Timing parity #257 follows #1386 before #1387. No price or bill may gate #257. The existing M14 epic prerequisite supplies common actor identity and engagement evidence for timing as well as provider lineage for pricing.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)
