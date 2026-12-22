---
schema: "aitm.story/v0"
id: 1408
title: "[Spike] How can we safely remove orphaned test repositories with GitHub CLI or GraphQL?"
kind: "spike"
state: "refine"
issue: "https://github.com/kburson/aitm/issues/1408"
parent: null
children: []
blocking: []
created: "2026-12-22T15:38:37Z"
updated: "2026-12-22T15:39:01Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: "#1400 and #1401"
files: {"events": "events.jsonl", "plan": ["plan/findings.md"]}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] How can we safely remove orphaned test repositories with GitHub CLI or GraphQL?

Research for #1400 and #1401 · P1 · S · Two-hour ceiling

Compare GitHub CLI, REST through gh and GraphQL against live schema, local authentication metadata and official documentation. Determine what works with the current account and what requires a new scope. Design a read-only inventory, explicit repository list approval and revalidation before any future deletion.

- [x] Establish supported paths, required rights and limitations without changing credentials or deleting anything.
- [x] Reject ordinary, uncertain, renamed, transferred, replaced, changed and unapproved repositories with offline controls. A name pattern alone never authorizes deletion.
- [x] Specify owner evidence, exact candidate list, post-delete checks, failure handling and a no-change option. Document findings and decision.

Research only. No product change or expanded manual delivery. Do not create or delete resources for this spike. The owner requires a presented list and explicit approval for any repository deletion.

Delivery status · Refine · [Findings and offline controls](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1408/plan/findings.md) recorded. REST needs authorization. No GraphQL deletion mutation found. No deletion approved.
