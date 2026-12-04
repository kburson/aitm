---
schema: "aitm.story/v0"
id: 926
title: "[External adapters C05 follow-up] Route publication retained refs through the selected repository"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/926"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:07:29Z"
updated: "2026-12-04T08:07:29Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route publication retained refs through the selected repository

Preserve exact native create-only ref behavior, zero expected object
width, fallback readback, idempotent same-object retention and refusal.
Retire one legacy row and route the associated raw create call.
