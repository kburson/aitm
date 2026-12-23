---
schema: "aitm.story/v0"
id: 1414
title: "Provision a governed branch and draft PR through the installed provider"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1414"
parent: 1
priority: "P1"
children: []
blocking: [1176, 1415]
created: "2026-12-23T01:41:46Z"
updated: "2026-12-23T03:36:50Z"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1176"
files: {"events": "events.jsonl", "plan": ["plan/delivery-checklist.md", "plan/2026-12-23-1414-provision.md"]}
expansions: []
trips: []
blocked-by: [1413]
last-branch: "planning"
rank: 348.2
---

# Provision a governed branch and draft PR through the installed provider

Parent #1 · P1 · Rank 348.2 · Prerequisite for #1176 · 4 agent-hours · M

- [x] Prove unqualified create refusal first. Require exact authorized branch, base, target, actor and draft identity through the installed lifecycle.
- [x] Exercise branch-only partial success, lost reply and cold restart. Reject name reuse and foreign PR substitution without duplicate effects or destructive cleanup.
- [x] Preserve receipts for #1176. Keep production disabled.

Delivery status · Done · [PR #1417](https://github.com/kburson/aitm/pull/1417) merged. [Signed verification, #1176 handoff and Agent Cost](https://github.com/kburson/aitm/blob/9695d32a4a5757007349f44c334b5d6120d32935/.aitm/stories/014/1414/retro/close.md). Live qualification remains with #1176.
