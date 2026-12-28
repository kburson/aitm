---
{
  "blocked-by": [
    1401,
    1412,
    1413,
    1414,
    1415,
    1419
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-23-1176-exclusive-results.md",
    "plan/2026-12-23-1176-exclusive.md",
    "plan/2026-12-23-1176-intake.md",
    "plan/delivery-checklist.md",
    "plan/reviews/exclusive.md",
    "retro/exclusive-writer.md"
  ],
  "id": 1176,
  "issue": "https://github.com/kburson/aitm/issues/1176",
  "kind": "story",
  "origin": ".aitm/stories/005/524/plan/provider.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "refine",
  "title": "[M2/M3] Qualify live governed GitHub PR activation after broker and harness acceptance",
  "trips": []
}
---

# [M2/M3] Qualify live governed GitHub PR activation after broker and harness acceptance

[Issue](https://github.com/kburson/aitm/issues/1176)

Parent #1 · Rank 510

Owner-approved follow-up to #524 under #1. Keep live governed PR mutations disabled while the M3 harness and broker route remain unqualified. The tested provider and isolated host qualification can ship independently.

- Verify installed M3 identity, operation-bound attestation and independent broker authorization with the exact installed GitHub provider and host policy.
- Recheck #158 and #159. Refuse any production landing that cannot enforce PR identity, current review, CI, source, base and stop state together. Qualify non-default and composed targets separately.
- Exercise authorized provision, push, ready, retarget, merge, retirement and ambiguous-response recovery on explicitly approved resources. Preserve operation receipts and refusal evidence.
- Require separate production approval. No production activation, cutover or public package publication follows from #524.

Exclusive writer trial estimate 4 agent-hours · M. Remaining live work requires re-estimation.

Delivery status · Refine · Exclusive writer trial complete. [Reviewed results](https://github.com/kburson/aitm/blob/planning/.aitm/stories/011/1176/plan/2026-12-23-1176-exclusive-results.md) · [Signed attempt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/011/1176/retro/exclusive-writer.md). Owner deletion pending. Installed qualification and atomic enforcement remain open. No production changes.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

