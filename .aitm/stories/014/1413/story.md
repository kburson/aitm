---
{
  "blocked-by": [
    1412
  ],
  "blocking": [
    1176,
    1414
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-23-1413-adapter.md",
    "plan/2026-12-23-1413-ready.md",
    "plan/checks-1416.json",
    "plan/delivery-checklist.md",
    "plan/hold-1416.json",
    "plan/installed-1416.md",
    "plan/reviews/ready.md",
    "plan/reviews/source-1416.md",
    "plan/verified-1416.json",
    "retro/close.md"
  ],
  "id": 1413,
  "issue": "https://github.com/kburson/aitm/issues/1413",
  "kind": "story",
  "origin": ".aitm/stories/014/1413/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Bind the installed local coordinator to a single-use GitHub broker",
  "trips": []
}
---

# Bind the installed local coordinator to a single-use GitHub broker

[Issue](https://github.com/kburson/aitm/issues/1413)

Parent #1 · P1 · Rank 348.1 · Prerequisite for #1176 · 4 agent-hours · M

- [x] Exercise one readiness operation through installed Core and #1401 with a separately authorized local broker. Pin installation, policy, role, attempt, scope and current host evidence.
- [x] Reject wrong actor, changed operation, expiry, stop and replay. Prove durable one-send recovery with independent fresh reads. Preserve unmounted refusal.
- [x] Use provider-neutral agent roles on one Mac. No required GitHub App. Live operation proof belongs to #1176 on approved resources.

Delivery status · Done · [PR #1416](https://github.com/kburson/aitm/pull/1416) merged. [Signed verification, #1176 handoff and Agent Cost](https://github.com/kburson/aitm/blob/6bbffcaf432cc21f1737d0ac217fb04c8669c73e/.aitm/stories/014/1413/retro/close.md). Live qualification remains with #1176.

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

