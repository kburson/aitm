---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/execution.md",
    "retro/findings.md"
  ],
  "id": 1346,
  "issue": "https://github.com/kburson/aitm/issues/1346",
  "kind": "spike",
  "origin": ".aitm/stories/012/1249/retro/renewal.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Does migration leave usable links to archived stories?",
  "trips": []
}
---

# [Spike] Does migration leave usable links to archived stories?

[Issue](https://github.com/kburson/aitm/issues/1346)

Independent research for #1249 under #1243 · P1 · S · Two-hour timebox. No implementation approval.

## Question and experiment

Does the current candidate create dangling or actionable relationships at cutover, or are those links already inert? The earlier 330-ID parent traversal measured reachability only.

- Build tiny fixtures with a manual terminal snapshot, active parent, sibling, prerequisite, dependent and unrelated control. Vary one edge at a time. Include unresolved-host and opaque records separately.
- Compare unchanged trunk and candidate with archive opt-in off and on where supported. On restored copies inspect prediction, actual emitted streams, archived bytes, relationships and eligibility after reopening. Attempt a held pickup and a new link to a held ID, with an unrelated valid operation as control.
- Record which IDs are archived, held, active or missing, and whether each edge resolves. Distinguish rejection before cutover from a published invalid graph. On a private read-only planning export, count the impact of broad exclusion without applying it.

The hypothesis is refuted for a fixture if every active reference resolves, held records stay ineligible and unrelated work succeeds. Otherwise report the smallest failing graph and first failing boundary. Do not assume excluding the entire connected component is safe.

## Evidence and stopping rule

Use unchanged trunk f4c112179 and the isolated candidate 67b44d1dd where applicable. Pin full revisions and fixture inputs. Use disposable offline copies, injected fakes and temporary probes only. No product edits, live calls, pilot retries or private data in reports.

- [x] Retain a reproducible procedure, expected versus observed results and the counterexample or negative control.
- [x] Report supported, refuted or inconclusive, with limitations and the smallest next decision, including leaving the code unchanged. Stop at the timebox and report missing evidence. Any fix requires a separate decision.

[Original observations](https://github.com/kburson/aitm/blob/6c6b1517a/.aitm/stories/012/1249/retro/renewal.md)

Research complete. [Findings](retro/findings.md) · [Shared review and Agent Cost](../1346/retro/execution.md). No product change.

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
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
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

