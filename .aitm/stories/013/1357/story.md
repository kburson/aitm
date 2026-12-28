---
{
  "blocked-by": [],
  "blocking": [
    1358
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
  "id": 1357,
  "issue": "https://github.com/kburson/aitm/issues/1357",
  "kind": "story",
  "origin": ".aitm/stories/013/1356/plan/implementation.md",
  "parent": 1356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Local 1 · Identify the private build and read current project inputs",
  "trips": []
}
---

# Local 1 · Identify the private build and read current project inputs

[Issue](https://github.com/kburson/aitm/issues/1357)

Prove the private build and a one-shot GET-only reader in a fresh process, following #1363. The selected local GitHub CLI login may have write permissions.

Prove the private build and a one-shot GET-only reader in a fresh process, following #1363. The selected local GitHub CLI login may have write permissions.

**Owner authorized #1357 only.** [PR #1364](https://github.com/kburson/aitm/pull/1364) · [Qualification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1357/retro/qualification.md). Parent #1356 · P2 · 4 preliminary agent-hours.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [x] Check build and executable digests, repository, policy, origin and local versus remote heads. Reject stale PATH selections and missing objects.
- [x] Use the installed GitHub adapter’s fixed REST operations through an explicitly approved CLI account. No Core activation, provider fallback, caller paths, GraphQL, POST, token extraction or new credential storage.
- [x] Validate the 15 GET invocations, actor at both ends, 60-second deadline, numeric Project 24 fields, issue, parent, both dependency directions and refs. Reject every write before dispatch. Hold on incomplete, paginated, expired or changed inputs.
- [x] Record fresh installed proof outside the source checkout before releasing the dependency on #1358–#1362. If the four-hour cap is at risk, split build provenance from reader qualification and keep the gate closed until both pass.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered in [PR #1364](https://github.com/kburson/aitm/pull/1364) at 0ce4be86f88449e423ba117299ffe7e248e77977. Independent SAR and XPR accepted, trusted verification passed and installed trunk qualification reproduced the candidate results. [Verification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1357/retro/qualification.md). The reader constrains application operations. The underlying login remains write-capable. No successor pickup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · 5425485af | 8,832 | 24,454 | 37,990 | 0.09562976 | Unknown |
| Grok 4.7 · b31fc19bf | 8,832 | 24,408 | 7,379 | 0.03315204 | Unknown |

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

