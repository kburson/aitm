---
schema: "aitm.story/v0"
id: 1412
title: "[Spike] Can protected GitHub landing enforce the designated PR at write time?"
kind: "spike"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1412"
parent: null
priority: "P1"
children: []
blocking: [1176, 1413]
created: "2026-12-23T01:41:45Z"
updated: "2026-12-23T02:03:47Z"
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

- [ ] Repeat #158 and #1405 against one approved disposable public repository with synthetic inputs, separate owner, machine reviewer and Actions. Compare a stable landing to two PRs with identical objects and different review decisions.
- [ ] Test moved base, changed head, withdrawn approval, changed CI, stop order and lost reply where the candidate survives. Stop a route on its first disproving counterexample. Distinguish modeled results and actual writes.
- [ ] Record limits and recommendation, remove reviewer access, verify private evidence recovery and owner cleanup. No product or production changes.

Delivery status · In review · [Independent findings accepted](https://github.com/kburson/aitm/blob/dda98faaf31d74c9c7441dea49ac4fce32dd6816/.aitm/stories/014/1412/plan/findings.md). Access revoked. Private archive restored. Awaiting verified owner deletion.
