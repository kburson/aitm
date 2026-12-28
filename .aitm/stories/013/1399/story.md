---
{
  "blocked-by": [],
  "blocking": [
    1402
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-22-1399-migration-history.md",
    "plan/delivery-checklist.md",
    "plan/experiment.md",
    "plan/installed-1407.md",
    "plan/investigation.md",
    "plan/repair.md",
    "plan/reviews/repair.md",
    "plan/reviews/source-1407.md",
    "plan/verified-1407.json",
    "retro/close.md"
  ],
  "id": 1399,
  "issue": "https://github.com/kburson/aitm/issues/1399",
  "kind": "defect",
  "origin": ".aitm/stories/013/1399/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Defect] Recover child reconciliation during v0 migration",
  "trips": []
}
---

# [Defect] Recover child reconciliation during v0 migration

[Issue](https://github.com/kburson/aitm/issues/1399)

Parent #1 · P1 · Rank 346 · Defect from #1249 · 4 agent-hours · M

Installed Core at 5a2b0f789 against planning 19272643b rejects core.children.reconciled at #1171 line 5 and #1380 and #1381 line 6. Three required events prevent cutover across 795 stories. The separate 52 unresolved plan sources affect issuance.

- [x] Reproduce with isolated fixtures first. Validate replacement membership, reciprocal parents, removed edges, order, replay and malformed or conflicting records. Keep unknown required events blocking.
- [x] Rehearse against a fresh immutable copy of the real history. Preserve original bytes and active relationships. Classify every issuance hold with provenance and prevent unqualified issuance. Reconcile the existing #1 parent differences including #614 and #1141.
- [x] Demonstrate a reproducible prediction, restart and restoration with zero unresolved cutover blockers. Never rewrite shared history.

[Original acceptance](https://github.com/kburson/aitm/blob/19272643b/.aitm/stories/012/1243/design/self-adoption.md) · [Pilot evidence](https://github.com/kburson/aitm/blob/9f67dbd71/.aitm/stories/012/1249/retro/operator-card.md)

Delivery status · Done · [PR #1407](https://github.com/kburson/aitm/pull/1407) delivered to trunk at 58655ed3bdb9499cfa3958d0132235abc8853944. [Signed verification and Agent Cost](https://github.com/kburson/aitm/blob/4ca99639e068452bcd7a2a11d097f05f3add3486/.aitm/stories/013/1399/retro/close.md). Live self-adoption remains gated by #1402.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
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
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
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

