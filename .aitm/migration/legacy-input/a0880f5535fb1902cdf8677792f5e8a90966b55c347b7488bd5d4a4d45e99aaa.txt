---
schema: "aitm.story/v0"
id: 1348
title: "[Spike] Test incremental adoption of the existing AITM backlog"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1348"
parent: null
children: []
blocking: []
created: "2026-12-19T20:57:44Z"
updated: "2026-12-19T21:04:26Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/1/story.md"
files: {"events": "events.jsonl", "plan": []}
blocked-by: []
last-branch: "planning"
---

# [Spike] Test incremental adoption of the existing AITM backlog

Internal use of AITM under #1 · P1 · S · Two research hours maximum. Independent of the completed #1243 bootstrap.

## Question and experiment

Can an existing story become native independently while preserving its number, dependencies and evidence? Compare an isolated story, its connected graph and full read-only inventory. Test a fresh namespace as a control. Identify unsupported or ambiguous operations. No production apply.

## Exit criteria

- [x] Pin inputs, run the experiment and retain reproducible evidence privately.
- [x] Report observed behavior, limitations, and the smallest next decision. An inconclusive result is acceptable at the timebox.

Research only. No product edits, production activation, live migration, hosted delivery, or changes to the existing pilot.

[Research findings](retro/findings.md) · [Independent review and shared cost](../1350/retro/execution.md)
