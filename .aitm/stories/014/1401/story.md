---
schema: "aitm.story/v0"
id: 1401
title: "[Defect] Restore the missing governed GitHub PR execution path"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1401"
parent: 1
rank: 348
priority: "P1"
children: []
blocking: [1176]
blocked-by: []
created: "2026-12-22T13:35:44Z"
updated: "2026-12-23T01:12:19Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1176"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/delivery-checklist.md", "plan/hosted-preflight.md", "plan/2026-12-22-1401-machine-review.md", "plan/2026-12-22-1401-public-trial.md", "plan/2026-12-22-1401-roles.md", "plan/2026-12-23-1401-ordered.md", "plan/2026-12-23-1401-catalog.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Restore the missing governed GitHub PR execution path

Parent #1 · P1 · Rank 348 · Defect from #1176 · 4 agent-hours · M

At 5a2b0f789 GitHub.publish and perform_managed return unsupported and qualify_ordered returns None. The broker is a fixture. #1176 remains open and owns live qualification. This defect covers the missing implementation and refusal tests.

- [ ] Prove refusal first. Bind the installed provider, host policy, actor, operation, current PR, head, base, review, CI and stop state to independent broker authorization. Preserve refusal when any binding or atomic enforcement is unavailable.
- [ ] Test authorized and ambiguous operations with controlled doubles, durable restart and independent readback. Exercise the moved-base case from #158. #159 was closed not planned and supplies no qualifying evidence.
- [ ] Hand the exact reviewed candidate to #1176. No enabling production writes from this issue. Split at refinement before exceeding the leaf limit.

[Original acceptance](https://github.com/kburson/aitm/blob/19272643b/.aitm/stories/012/1243/design/self-adoption.md) · [Pilot evidence](https://github.com/kburson/aitm/blob/9f67dbd71/.aitm/stories/012/1249/retro/operator-card.md)

Delivery status · In review · [PR #1411](https://github.com/kburson/aitm/pull/1411) at 507be65cca2086cde122853bb45d94ec4f1d2d95 passed hosted jobs and installed probes. Trusted verifier awaits independent source review of the changed workflow and exact tree disposition.
