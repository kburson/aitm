---
schema: "aitm.story/v0"
id: 1419
title: "[Spike] Can one local writer bind the designated PR and order stop requests?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1419"
parent: null
priority: "P1"
children: []
blocking: [1176]
created: "2026-12-23T04:12:02Z"
updated: "2026-12-23T04:21:58Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
origin: "https://github.com/kburson/aitm/issues/1176"
files: {"events": "events.jsonl", "plan": ["plan/delivery-checklist.md", "plan/2026-12-23-1419-landing.md", "plan/findings.md"]}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Can one local writer bind the designated PR and order stop requests?

Independent investigation for #1176 following #1412 · P1 · S · Two-hour ceiling

- [x] Use local synthetic inputs to test equivalent PRs, including an independent actor between final read and conditional write. Distinguish cooperative agent rules from actual host enforcement.
- [x] Order stop before and during dispatch. Simulate process loss and restart. Verify stale pins and unresolved effects fail closed.
- [x] Record reproducible evidence, limitations and a recommendation. Report before any live trial. No hosted test resources, product code, activation or production changes.

Delivery status · Done · [Signed research, cleanup and Agent Cost](https://github.com/kburson/aitm/blob/16682ad76552a37d330299057b7967ef35178770/.aitm/stories/014/1419/retro/close.md). Local serialization alone is insufficient against an outside writer. No live activation.
