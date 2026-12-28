---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/findings.md"
  ],
  "id": 1344,
  "issue": "https://github.com/kburson/aitm/issues/1344",
  "kind": "spike",
  "origin": ".aitm/stories/012/1249/retro/renewal.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Can Core recover a completed GitHub projection after restart?",
  "trips": []
}
---

# [Spike] Can Core recover a completed GitHub projection after restart?

[Issue](https://github.com/kburson/aitm/issues/1344)

Independent research for #1249 under #1243 · P1 · S · Two-hour timebox. No implementation approval.

## Question and experiment

Does a pending graduation entry mean work remains, or does another durable record already prove completion? Rejection of a local-format receipt for GitHub only establishes that the formats differ.

- Trace the actual graduation, GitHub projector and restart reader for one synthetic parent and child. Identify the authoritative pending-work query and every source it reads. If no route exists, document the first missing connection.
- Compare no send, successful projection, lost reply after the board changed, and process exit before recording success. Restart twice on the same durable state with a fresh client. Include a local completion control and a mismatched project or operation.
- Record pending IDs, observed board state, receipt paths and send counts at each boundary. Distinguish an immutable historical entry from a retryable action.

The hypothesis of missing durable acknowledgement is refuted if correct completion survives restart with no resend while incomplete or mismatched work stays unresolved. Otherwise identify the first lost fact or missing capability. A board digest alone cannot establish queue state.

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

