---
{
  "blocked-by": [
    1361
  ],
  "blocking": [],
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
  "id": 1362,
  "issue": "https://github.com/kburson/aitm/issues/1362",
  "kind": "story",
  "origin": ".aitm/stories/013/1356/plan/implementation.md",
  "parent": 1356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Local 6 · Rehearse the installed workflow on #1239 and hand off",
  "trips": []
}
---

# Local 6 · Rehearse the installed workflow on #1239 and hand off

[Issue](https://github.com/kburson/aitm/issues/1362)

Qualify identity and baseline unit evidence for #1239 from a fresh installation. This is a tooling rehearsal only.

Owner approved the revised #1356 plan and #1362 pickup after #1361 passed. P2 · 4 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Use the guide alone to verify build provenance, the installed read session, exact acknowledged discrepancies, identity, links and the baseline Core unit result. A unit pass alone is insufficient.
- [x] Demonstrate one attempt per check, restart verification, no duplicate execution, stale holds, conflict handling, isolation and recovery on disposable copies.
- [x] Compare before and after GitHub, Project 24 and planning evidence for #1, #1239 and #1240. Prove no duplicate lifecycle, lost history or changed refs.
- [x] Archive a sanitized qualification note with every gate, teardown and limitations. Leave #1239 open for its separate export contract, implementation, D2 and Viewer handoff.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1370](https://github.com/kburson/aitm/pull/1370) at 166e2da726cc899d997c1f3605a981ba9173c47b. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1362/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. Private baseline only. #1239 remains open for separate authorization.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · 594fac146 | 1,152 | 26,122 | 11,621 | 0.04166564 | Unknown |
| Grok 4.7 · 594fac146 SAR follow-up | 8,832 | 14,638 | 1,560 | 0.01463768 | Unknown |
| Grok 4.7 · ced23662f | 8,832 | 16,947 | 3,178 | 0.01950852 | Unknown |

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

