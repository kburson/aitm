---
schema: "aitm.story/v0"
id: 1415
title: "Retire only an owned managed PR and branch through the installed provider"
kind: "story"
state: "ready-for-plan"
issue: "https://github.com/kburson/aitm/issues/1415"
parent: 1
priority: "P1"
children: []
blocking: [1176]
created: "2026-12-23T01:41:47Z"
updated: "2026-12-23T03:37:43Z"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1176"
files: {"events": "events.jsonl", "plan": ["plan/delivery-checklist.md", "plan/2026-12-23-1415-retire.md"]}
expansions: []
trips: []
blocked-by: [1414]
last-branch: "planning"
rank: 348.3
---

# Retire only an owned managed PR and branch through the installed provider

Parent #1 · P1 · Rank 348.3 · Prerequisite for #1176 · 4 agent-hours · M

- [ ] Require authenticated ownership, exact PR, unchanged branch incarnation and retirement authorization. Refuse stale or foreign work.
- [ ] Exercise partial close, moved ref, absence proof, lost reply and restart. Preserve unrelated refs and pending work on ambiguity.
- [ ] Hand the installed candidate and receipts to #1176. Keep production disabled.

Delivery status · Ready for Planning · Installed route missing. Reuse Core C84 and C85 for controlled host retirement. Four agent-hours.
