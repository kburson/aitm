---
{
  "blocked-by": [
    1360
  ],
  "blocking": [
    1362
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
  "id": 1361,
  "issue": "https://github.com/kburson/aitm/issues/1361",
  "kind": "story",
  "origin": ".aitm/stories/013/1356/plan/implementation.md",
  "parent": 1356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Local 5 · Recheck evidence against current authorities at use",
  "trips": []
}
---

# Local 5 · Recheck evidence against current authorities at use

[Issue](https://github.com/kburson/aitm/issues/1361)

Expose the local checks in Core and make the consumer refresh inputs before reporting evidence as current.

Owner approved the revised #1356 plan and #1361 pickup after #1360 passed. P2 · 4 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Take two new complete observations per assessment. Check prior evidence before reporting success. Reject missing authority, inconsistent heads, material changes and rewritten ancestry.
- [x] Permit a stable unrelated descendant only with all six pinned files unchanged. Even incidental #1 file edits hold. Comment-only timestamp changes do not. Test both cases.
- [x] Prove replay rechecks current authorities and cannot create evidence or grant new credit. Surface failure, stale and unavailable separately. Never transition, publish, merge or close.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1368](https://github.com/kburson/aitm/pull/1368) at 0a55b817fe7fac973e4286948d1b5db71b96cfbb. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1361/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. Private CLI with synthetic authorities only. No live #1239 execution. No successor pickup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · fd208c808 | 8,832 | 29,370 | 16,872 | 0.05589192 | Unknown |
| Grok 4.7 · b83931e9a | 8,832 | 32,282 | 14,594 | 0.05322496 | Unknown |
| Grok 4.7 · b83931e9a XPR adjudication | 8,832 | 19,138 | 3,644 | 0.02194904 | Unknown |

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

