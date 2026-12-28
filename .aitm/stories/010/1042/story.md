---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-12-05-restart-boundaries.md",
    "attachments/restart-fixture-control.json"
  ],
  "id": 1042,
  "issue": "https://github.com/kburson/aitm/issues/1042",
  "kind": "spike",
  "origin": ".aitm/stories/004/468/attachments/2026-12-05-idle-forwarded-publication.md",
  "parent": 468,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Measure same-chat Desktop recovery across restart for #468",
  "trips": []
}
---

# [Spike] Measure same-chat Desktop recovery across restart for #468

[Issue](https://github.com/kburson/aitm/issues/1042)

[GitHub #1042](https://github.com/kburson/aitm/issues/1042)

## Outcome

Determine which #468 recovery evidence survives restart and what an exact same-chat resume can recover without a follow-up or manual transcript handoff.

## Acceptance

- Enroll a known story and exact attempt in a private store before starting the experiment. Separate helper process restart from Desktop runtime restart, and record which one each witness exercises.
- Exercise recovery with the terminal observer unavailable across completion. Confirm what survived, which trigger reopened it, whether original attribution and receipt bytes stay stable after selecting another story, and how unresolved evidence remains pending.
- On the disposable Desktop route, account for the terminal flush and resume or interruption semantics. Record whether the existing trusted SessionStart route actually fires. Report explicitly if the active hook-runtime boundary cannot be exercised.
- Verify a lookup and replay of the identical simulated batch on an isolated fixture remote. Retain only sanitized evidence artifacts.

Research child of #468. No production activation, hook trust changes or synthetic protected writes.

## Evidence

[Research findings](attachments/2026-12-05-restart-boundaries.md).


## Research closeout

The detached observer survived a real Desktop quit and reopen, matched the same chat and recovered the original story after re-selection without another prompt. Fixture replay preserved the original bytes. #468 subsequently repeated the recovery on a prospectively enrolled exact turn and reached protected planning.

The research is complete. [#468 delivery](../../004/468/retro/2026-12-05-468-delivery.md) used these results. [Linked implementation PR #1043](https://github.com/kburson/aitm/pull/1043)

### Agent Cost

| Measured scope | Cached input tokens | New input tokens | Output tokens |
| --- | ---: | ---: | ---: |
| Restart and replay of the existing receipt | 0 | 0 | 0 |

The zero counts are incremental tokens for the restart and replay operation. The original model turn is already accounted for in its composer evidence. Overall Estimate, Actual, and billed cost are unknown. This table covers the stated witness and excludes unmeasured research and coordination.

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

