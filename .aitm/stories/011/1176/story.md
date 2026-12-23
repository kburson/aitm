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
updated: "2026-12-23T04:21:38Z"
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

Delivery status · Refine · #1413–1415 passed combined controlled replay. [#1419 local writer limits](https://github.com/kburson/aitm/blob/15100d0d5366a1927488a89042957f1919097c8c/.aitm/stories/014/1419/plan/findings.md) and #1412 prevent automatic landing qualification. Owner report required before live trials. No production grant.
