---
{
  "blocked-by": [
    1359
  ],
  "blocking": [
    1361
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/agent-cost.md",
    "retro/checks.json",
    "retro/qualification.md",
    "retro/trunk-jobs.json",
    "retro/verified.json"
  ],
  "id": 1360,
  "issue": "https://github.com/kburson/aitm/issues/1360",
  "kind": "story",
  "origin": ".aitm/stories/013/1356/plan/implementation.md",
  "parent": 1356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Local 4 · Bind local receipts to the actual check and result",
  "trips": []
}
---

# Local 4 · Bind local receipts to the actual check and result

[Issue](https://github.com/kburson/aitm/issues/1360)

Record what the trusted local runner executed against the selected snapshot.

Owner approved the revised #1356 plan and #1360 pickup after #1359 passed. P2 · 4 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Predeclare allowed operations and pin command, executable, environment policy, inputs and expected outcome before execution.
- [x] Separate the runner from the reader’s HOME and authentication. Use a credential-free test environment. Reject substitute commands even with identical output, wrong challenges, changed inputs, missing trust material and copied receipts.
- [x] Store failure as failure. On same-cycle retry consult #1359 before launch and return replay without a second execution or credit. A deliberate new cycle requires a new challenge and execution.
- [x] Document local trust limits and demonstrate why a receipt never authorizes delivery.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1367](https://github.com/kburson/aitm/pull/1367) at b516a291b08de976a2265ad385f5623fbe738798. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1360/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. Private advisory checks only. No live #1239 execution. No successor pickup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · ab3c23743 | 8,832 | 24,780 | 11,233 | 0.04126716 | Unknown |

Codex usage cannot be attributed separately. No inferred total.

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

