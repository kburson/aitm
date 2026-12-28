---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-12-04-recovery-findings.md",
    "attachments/final-turn-probe-results.json"
  ],
  "id": 1038,
  "issue": "https://github.com/kburson/aitm/issues/1038",
  "kind": "spike",
  "origin": ".aitm/stories/004/468/design/2026-12-04-desktop-effort-closeout.md",
  "parent": 468,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Compare final-turn recovery and closeout paths for Codex Desktop",
  "trips": []
}
---

# [Spike] Compare final-turn recovery and closeout paths for Codex Desktop

[Issue](https://github.com/kburson/aitm/issues/1038)

Research child of [#468](https://github.com/kburson/aitm/issues/468). Compare a single terminal callback, exact next-boundary replay, and a bounded retry after terminal flush.

[Findings and reproduction](attachments/2026-12-04-recovery-findings.md). The spike recommends a bounded async Stop candidate with durable same-chat catch-up. Current Desktop dispatch and idle final-turn publication are live qualification gates in #468.

## Closeout

GitHub marked the spike completed and Project 24 shows Done. [Linked PR #1039](https://github.com/kburson/aitm/pull/1039) landed the findings and reproduction artifacts on planning.

## Agent Cost

| Activity | Observed engagement | Cached input tokens | New input tokens | Output tokens | Cost |
| --- | --- | ---: | ---: | ---: | --- |
| Owning-chat research and verification | Unknown | Unknown | Unknown | Unknown | Unknown |
| Isolated fixture subprocesses | Timings in the findings | 0 | 0 | 0 | No model calls |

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

