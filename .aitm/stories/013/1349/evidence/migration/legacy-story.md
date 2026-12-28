---
schema: "aitm.story/v0"
id: 1349
title: "[Spike] Trace a local story through the installed delivery workflow"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1349"
parent: null
children: []
blocking: []
created: "2026-12-19T20:57:45Z"
updated: "2026-12-19T21:04:26Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/1/story.md"
files: {"events": "events.jsonl", "plan": []}
blocked-by: []
last-branch: "planning"
---

# [Spike] Trace a local story through the installed delivery workflow

Internal use of AITM under #1 · P1 · S · Two research hours maximum. Independent of the completed #1243 bootstrap.

## Question and experiment

How far can we take a real workflow with the installed CLI alone? Exercise an offline synthetic story, identify the first blocker, and trace remaining steps through installed tests and source where necessary. Separate native steps, manual inputs and unavailable capabilities. No actual product delivery.

## Exit criteria

- [x] Pin inputs, run the experiment and retain reproducible evidence privately.
- [x] Report observed behavior, limitations, and the smallest next decision. An inconclusive result is acceptable at the timebox.

Research only. No product edits, production activation, live migration, hosted delivery, or changes to the existing pilot.

[Research findings](retro/findings.md) · [Independent review and shared cost](../1350/retro/execution.md)
