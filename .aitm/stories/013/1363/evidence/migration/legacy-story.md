---
schema: "aitm.story/v0"
id: 1363
title: "[Spike] Prove read-only GitHub access for #1357 against #1239"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1363"
parent: null
children: []
blocking: []
created: "2026-12-20T04:53:20Z"
updated: "2026-12-20T04:57:22Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: ".aitm/stories/013/1357/story.md"
files: {"events": "events.jsonl", "plan": []}
blocked-by: []
last-branch: "planning"
---

# [Spike] Prove read-only GitHub access for #1357 against #1239

Independent research for #1 and #1357 after the #1356 review · P1 · S · Two research hours maximum.

Can a fresh, explicitly authorized local process read the actual issue, parent, dependency directions, Project 24 and source/planning heads without Core initialization or a write path?

- [x] Test a narrowly selected read client against #1239 and compare both relationship directions and board fields with existing planning.
- [x] Demonstrate the transport boundary, credential lifetime and failure behavior, including incomplete data, expired authorization and attempted writes on doubles.
- [x] Record exact results, remaining trust assumptions and the recommendation for #1357 before any implementation.

No product changes, activation, new credential grants, migration, delivery or live writes outside spike tracking.

[Findings and cost](retro/findings.md)
