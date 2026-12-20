---
schema: "aitm.story/v0"
id: 1353
title: "[Spike] Rehearse evidence-only attachment to existing #1239"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1353"
parent: null
children: []
blocking: []
created: "2026-12-20T00:22:26Z"
updated: "2026-12-20T00:26:06Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: ".aitm/stories/013/1352/retro/findings.md"
files: {"events": "events.jsonl", "plan": []}
blocked-by: []
last-branch: "planning"
---

# [Spike] Rehearse evidence-only attachment to existing #1239

Independent research for #1 following #1352 · P1 · S · Two research hours maximum.

Can a disposable resolver attach separately captured evidence to GitHub #1239 and its existing v0 history while keeping one story and one lifecycle?

- [x] Resolve the actual read-only issue, planning record, parent and dependency. Exercise a separate installed evidence capture and independently recheck the attachment after restart.
- [x] Test identity conflicts, source drift, unrelated changes, replay, concurrent attempts, interrupted writes and proof substitution on copies.
- [x] Document findings, limitations and a recommendation before product work.

No product edits, migration, activation, delivery or changes to #1239. Only spike tracking may change.

[Findings and cost](retro/findings.md)
