---
schema: "aitm.story/v0"
id: 1405
title: "[Spike] What prevents a moved base or revoked approval from landing a PR?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1405"
parent: null
children: []
blocking: []
created: "2026-12-22T14:29:20Z"
updated: "2026-12-22T14:50:59Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: "#1401 and #1176"
files: {"events": "events.jsonl", "plan": ["plan/findings.md"]}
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

- [x] Pin revisions, inputs, expected outcomes and negative controls. Save reproducible results and limits.
- [x] Report supported, refuted or inconclusive. Identify the smallest reliable next decision and a no-change option. Stop at the timebox or when the question is answered.

Read-only observations, offline disposable probes and synthetic inputs only. No product changes, new hosted resources, credential changes, operational writes, release or cutover. No expansion of the manual delivery exception. Replan after all four investigations.

Delivery status · Done · [Research signoff and Agent Cost](https://github.com/kburson/aitm/blob/7896c2a739fbbd08bf5427d1ea30be2ee1216bd0/.aitm/stories/014/1405/retro/close.md). Administrative research only. No product delivery credit.
