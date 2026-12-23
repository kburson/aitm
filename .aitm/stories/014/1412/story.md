---
schema: "aitm.story/v0"
id: 1412
title: "[Spike] Can protected GitHub landing enforce the designated PR at write time?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1412"
parent: null
priority: "P1"
children: []
blocking: [1176, 1413]
created: "2026-12-23T01:41:45Z"
updated: "2026-12-23T02:09:22Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
origin: "https://github.com/kburson/aitm/issues/1176"
files: {"events": "events.jsonl", "plan": ["plan/2026-12-23-1412-landing.md", "plan/delivery-checklist.md", "plan/findings.md"]}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Can protected GitHub landing enforce the designated PR at write time?

Independent investigation for #1176 · P1 · S · Two-hour ceiling

- [x] Repeat #158 and #1405 against one approved disposable public repository with synthetic inputs, separate owner, machine reviewer and Actions. Compare a stable landing to two PRs with identical objects and different review decisions.
- [x] Test moved base, changed head, withdrawn approval, changed CI, stop order and lost reply where the candidate survives. Stop a route on its first disproving counterexample. Distinguish modeled results and actual writes.
- [x] Record limits and recommendation, remove reviewer access, verify private evidence recovery and owner cleanup. No product or production changes.

Delivery status · Done · [Signed research, cleanup and Agent Cost](https://github.com/kburson/aitm/blob/d919a047761edd5c504040b00521dd217ae4234e/.aitm/stories/014/1412/retro/close.md). Designated PR enforcement refuted. No live activation.
