---
schema: "aitm.story/v0"
id: 1351
title: "[Spike] Can installed Core support #1239 without migrating or replacing the backlog?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1351"
parent: null
children: []
blocking: []
created: "2026-12-19T23:01:10Z"
updated: "2026-12-19T23:06:20Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: ".aitm/stories/012/1239/story.md"
files: {"events": "events.jsonl", "plan": []}
blocked-by: []
last-branch: "planning"
---

# [Spike] Can installed Core support #1239 without migrating or replacing the backlog?

Research for #1 and #1239 following #1347–#1350 · P1 · S · Two-hour timebox.

## Experiment

On disposable copies compare direct operation under the existing project policy with a separate local planning store. Use the actual #1239 identity and acceptance text as read-only inputs. Check whether installed Core can retain a verifiable link, survive restart, detect drift and preserve the existing namespace, #1 parent, #1240 dependency and original history. Exercise the delivery boundary with synthetic evidence only.

- [x] Record exact inputs, isolation checks, positive and negative controls, and where the installed workflow stops.
- [x] Distinguish supporting local execution from authoritative GitHub delivery. Recommend the smallest safe next step or no change.

No product code changes, live delivery, migration, activation, publishing, or changes to #1239.

[Results, review hold and cost](retro/findings.md). Investigation complete. #1239 remains open.
