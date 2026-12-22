---
schema: "aitm.story/v0"
id: 1403
title: "[Spike] Can retained graduation and authenticated board reads reconstruct exact pending work?"
kind: "spike"
state: "refine"
issue: "https://github.com/kburson/aitm/issues/1403"
parent: null
children: []
blocking: []
created: "2026-12-22T14:29:18Z"
updated: "2026-12-22T14:34:49Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: "#1400"
files: {"events": "events.jsonl", "plan": ["plan/findings.md"]}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Can retained graduation and authenticated board reads reconstruct exact pending work?

Independent research for #1400 · P1 · S · Two-hour ceiling · Investigation 1 of 4

## Experiment

Replay the #1344 failure with a fresh process model. Compare retained operation evidence alone, adding a current board observation, and adding an operation-bound intent. Change one field, actor or operation at a time. Find the smallest durable input that separates a lost reply from no dispatch, stale ownership and success. Count resends and identify what Project 24 can actually expose.

## Evidence and stopping rule

- [x] Pin revisions, inputs, expected outcomes and negative controls. Save reproducible results and limits.
- [x] Report supported, refuted or inconclusive. Identify the smallest reliable next decision and a no-change option. Stop at the timebox or when the question is answered.

Read-only observations, offline disposable probes and synthetic inputs only. No product changes, new hosted resources, credential changes, operational writes, release or cutover. No expansion of the manual delivery exception. Replan after all four investigations.

Delivery status · Refine · [Investigation findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1403/plan/findings.md) · [Replan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-22-self-adoption-replan.md). No product delivery.
