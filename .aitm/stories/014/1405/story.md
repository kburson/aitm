---
schema: "aitm.story/v0"
id: 1405
title: "[Spike] What prevents a moved base or revoked approval from landing a PR?"
kind: "spike"
state: "refine"
issue: "https://github.com/kburson/aitm/issues/1405"
parent: null
children: []
blocking: []
created: "2026-12-22T14:29:20Z"
updated: "2026-12-22T14:30:17Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: "#1401 and #1176"
files: {"events": "events.jsonl", "plan": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] What prevents a moved base or revoked approval from landing a PR?

Independent research for #1401 and #1176 · P1 · S · Two-hour ceiling · Investigation 3 of 4

## Experiment

Check #158 and current read-only repository policy. Compare head-only merge, conditional ref update and any available queue or native mechanism against a stable control, a moved base, a changed head and a stop after authorization. Separate provider guarantees from modeled outcomes. Find the smallest enforceable path or record the missing guarantee.

## Evidence and stopping rule

- [ ] Pin revisions, inputs, expected outcomes and negative controls. Save reproducible results and limits.
- [ ] Report supported, refuted or inconclusive. Identify the smallest reliable next decision and a no-change option. Stop at the timebox or when the question is answered.

Read-only observations, offline disposable probes and synthetic inputs only. No product changes, new hosted resources, credential changes, operational writes, release or cutover. No expansion of the manual delivery exception. Replan after all four investigations.

Delivery status · Refine · Owner-requested investigation only. Compare existing behavior with negative controls before sizing implementation.
