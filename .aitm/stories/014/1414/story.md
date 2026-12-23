---
schema: "aitm.story/v0"
id: 1414
title: "Provision a governed branch and draft PR through the installed provider"
kind: "story"
state: "test"
issue: "https://github.com/kburson/aitm/issues/1414"
parent: 1
priority: "P1"
children: []
blocking: [1176, 1415]
created: "2026-12-23T01:41:46Z"
updated: "2026-12-23T03:14:43Z"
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

- [ ] Prove unqualified create refusal first. Require exact authorized branch, base, target, actor and draft identity through the installed lifecycle.
- [ ] Exercise branch-only partial success, lost reply and cold restart. Reject name reuse and foreign PR substitution without duplicate effects or destructive cleanup.
- [ ] Preserve receipts for #1176. Keep production disabled.

Delivery status · Test · [PR #1417](https://github.com/kburson/aitm/pull/1417) corrected at 145d62b3953bc0ad83ec941f5a350b72d3ed638a. Both new negative controls failed before repair. 388 tests plus four installed probes passed.
