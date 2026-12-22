---
schema: "aitm.story/v0"
id: 1404
title: "[Spike] Which installed capabilities can satisfy independent PR authorization?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1404"
parent: null
children: []
blocking: []
created: "2026-12-22T14:29:19Z"
updated: "2026-12-22T14:50:45Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: "#1401 and #1176"
files: {"events": "events.jsonl", "plan": ["plan/findings.md"]}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Which installed capabilities can satisfy independent PR authorization?

Independent research for #1401 and #1176 · P1 · S · Two-hour ceiling · Investigation 2 of 4

## Experiment

Trace an installed PR request to its first refusal. Inventory shipped identity, broker, harness and policy components. Compare an authorized synthetic request to expired, replayed, wrong-actor and unqualified inputs. Distinguish missing wiring from missing authority and identify which claims need a controlled hosted test.

## Evidence and stopping rule

- [x] Pin revisions, inputs, expected outcomes and negative controls. Save reproducible results and limits.
- [x] Report supported, refuted or inconclusive. Identify the smallest reliable next decision and a no-change option. Stop at the timebox or when the question is answered.

Read-only observations, offline disposable probes and synthetic inputs only. No product changes, new hosted resources, credential changes, operational writes, release or cutover. No expansion of the manual delivery exception. Replan after all four investigations.

Delivery status · Done · [Research signoff and Agent Cost](https://github.com/kburson/aitm/blob/7896c2a739fbbd08bf5427d1ea30be2ee1216bd0/.aitm/stories/014/1404/retro/close.md). Administrative research only. No product delivery credit.
