---
schema: "aitm.story/v0"
id: 1176
title: "[M2/M3] Qualify live governed GitHub PR activation after broker and harness acceptance"
kind: "story"
state: "refine"
issue: "https://github.com/kburson/aitm/issues/1176"
parent: 1
rank: 510
children: []
blocking: [1402]
blocked-by: [1401, 1412, 1413, 1414, 1415, 1419]
created: "2026-12-15T03:50:38Z"
updated: "2026-12-23T04:12:30Z"
last-branch: "planning"
estimate: {"agent-hours": null, "size": null}
origin: ".aitm/stories/005/524/plan/provider.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/delivery-checklist.md", "plan/2026-12-23-1176-intake.md"], "attachments": []}
expansions: []
trips: []
---

# [M2/M3] Qualify live governed GitHub PR activation after broker and harness acceptance

Parent #1 · Rank 510

Owner-approved follow-up to #524 under #1. Keep live governed PR mutations disabled while the M3 harness and broker route remain unqualified. The tested provider and isolated host qualification can ship independently.

- Verify installed M3 identity, operation-bound attestation and independent broker authorization with the exact installed GitHub provider and host policy.
- Recheck #158 and #159. Refuse any production landing that cannot enforce PR identity, current review, CI, source, base and stop state together. Qualify non-default and composed targets separately.
- Exercise authorized provision, push, ready, retarget, merge, retirement and ambiguous-response recovery on explicitly approved resources. Preserve operation receipts and refusal evidence.
- Require separate production approval. No production activation, cutover or public package publication follows from #524.

Estimate and implementation plan pending M3 intake.

Delivery status · Refine · All five predecessors closed. Combined installed replay passed 28 controlled cases. [#1412](https://github.com/kburson/aitm/issues/1412) still prevents qualified landing. Local spike #1419 approved. No live trial.
