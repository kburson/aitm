---
schema: "aitm.story/v0"
id: 1412
title: "[Spike] Can protected GitHub landing enforce the designated PR at write time?"
kind: "spike"
state: "refine"
issue: "https://github.com/kburson/aitm/issues/1412"
parent: null
priority: "P1"
children: []
blocking: [1176, 1413]
created: "2026-12-23T01:41:45Z"
updated: "2026-12-23T01:42:38Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
origin: "https://github.com/kburson/aitm/issues/1176"
files: {"events": "events.jsonl", "plan": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Can protected GitHub landing enforce the designated PR at write time?

Independent investigation for #1176 · P1 · S · Two-hour ceiling

- [ ] Repeat #158 and #1405 against one approved disposable public repository with synthetic inputs, separate owner, machine reviewer and Actions. Compare a stable landing to two PRs with identical objects and different review decisions.
- [ ] Test moved base, changed head, withdrawn approval, changed CI, stop order and lost reply where the candidate survives. Stop a route on its first disproving counterexample. Distinguish modeled results and actual writes.
- [ ] Record limits and recommendation, remove reviewer access, verify private evidence recovery and owner cleanup. No product or production changes.

Delivery status · Refine · Two-hour hosted feasibility spike. Owner approved one synthetic public repository, temporary machine reviewer access, Actions and protected test targets.
