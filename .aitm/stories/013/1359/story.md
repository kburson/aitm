---
{
  "blocked-by": [
    1358
  ],
  "blocking": [
    1360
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
  "id": 1359,
  "issue": "https://github.com/kburson/aitm/issues/1359",
  "kind": "story",
  "origin": ".aitm/stories/013/1356/plan/implementation.md",
  "parent": 1356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Local 3 · Keep private evidence separate and safe to replay",
  "trips": []
}
---

# Local 3 · Keep private evidence separate and safe to replay

[Issue](https://github.com/kburson/aitm/issues/1359)

Give a local check a durable attempt identity without creating workflow state.

Owner approved the revised #1356 plan and #1359 pickup after #1358 passed. P2 · 3 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Use a private versioned store outside Git. Require an injected temporary root for every test. Prove tests cannot resolve the operator’s journal or enrollment.
- [x] Claim repository, issue, project, cycle and check once. Concurrent or interrupted reservations must never silently rerun. Hold uncertain attempts, conflicting payloads, lost history and receipts copied to another cycle.
- [x] Return replay for an identical completed check without a second launch or credit. Preserve the original result, including failure. Verification is read-only.
- [x] Keep receipts private and preserve unknown cost and partial Actual. No automatic synchronization or credit.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1366](https://github.com/kburson/aitm/pull/1366) at b765f986536433d66083cbbf339ed52d9ee975a9. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1359/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. No live enrollment. Missing history and uncertain attempts remain held. No successor pickup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · a80f8891d | 8,832 | 19,172 | 17,400 | 0.0500344 | Unknown |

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

