---
schema: "aitm.story/v0"
id: 1352
title: "[Spike] Can Core attach execution evidence to an existing GitHub and v0 identity?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1352"
parent: null
children: []
blocking: []
created: "2026-12-20T00:12:43Z"
updated: "2026-12-20T00:18:10Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: ".aitm/stories/013/1351/retro/findings.md"
files: {"events": "events.jsonl", "plan": []}
blocked-by: []
last-branch: "planning"
---

# [Spike] Can Core attach execution evidence to an existing GitHub and v0 identity?

Independent research for #1 after #1351 · P1 · S · Two research hours maximum.

Use GitHub #1239 and its original planning record as read-only authorities. Can installed Core bind new execution evidence separately without issuing a second identity, converting the legacy backlog or creating an independent lifecycle?

- [x] Compare supported installed routes, separate evidence storage and a native positive control. Exercise real evidence writes on disposable fixtures where supported.
- [x] Test restart, identity collisions, changed issue and planning inputs, mismatched proof and replay. Inspect parent and blocker continuity. Distinguish native enforcement from an external comparison.
- [x] Record evidence, counterexamples, limitations and the smallest next decision.

No product edits, production activation, migration, pilot changes, delivery of #1239 or live writes outside research tracking.

[Findings and cost](retro/findings.md)
