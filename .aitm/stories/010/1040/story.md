---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-12-05-composer-observations.md"
  ],
  "id": 1040,
  "issue": "https://github.com/kburson/aitm/issues/1040",
  "kind": "spike",
  "origin": ".aitm/stories/004/468/attachments/2026-12-05-idle-forwarded-publication.md",
  "parent": 468,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Qualify ordinary Desktop composer completion for #468",
  "trips": []
}
---

# [Spike] Qualify ordinary Desktop composer completion for #468

[Issue](https://github.com/kburson/aitm/issues/1040)

[GitHub #1040](https://github.com/kburson/aitm/issues/1040)

## Outcome

Determine how an ordinary Codex Desktop composer turn exposes exact start and completion evidence to AITM #468 without a follow-up prompt.

## Acceptance

- Pin Desktop app and bundled runtime versions. Confirm the owning thread, exact retained file and native `composer` attribution.
- Compare the trusted lifecycle hook evidence with a bounded observer armed before the composer submit. Observe what is available at start, when the native terminal marker becomes readable, and whether the same completed turn stays idle without another prompt.
- Record source scope, exact enrollment timing, missed or duplicate records, elapsed time and any remaining manual step. Keep prompt text and raw identifiers in private state.
- Distinguish live composer observations from forwarded controls and historical replay. Demonstrate sanitized batch readback and no-op replay on a fixture remote during research.

Research child of #468. Make no production changes and publish no synthetic receipts to protected planning.

## Evidence

[Research findings and pending live control](attachments/2026-12-05-composer-observations.md).


## Research closeout

The pre-armed observer detected the exact ordinary Desktop terminal in 15.4 ms and verified fixture receipt bytes in 1.978 seconds. Exact fixture replay preserved the tip. A later marker-free control confirmed the same route without reading prompt text.

The research is complete. [#468 delivery](../../004/468/retro/2026-12-05-468-delivery.md) used these results. [Linked implementation PR #1043](https://github.com/kburson/aitm/pull/1043)

### Agent Cost

| Measured scope | Cached input tokens | New input tokens | Output tokens |
| --- | ---: | ---: | ---: |
| Ordinary composer fixture turn | 82,816 | 229 | 17 |

The fixture’s native turn lasted 1.425 seconds. Detection and publication timings are elapsed measurements. Overall Estimate, Actual, and billed cost are unknown. This table covers the stated witness and excludes unmeasured research and coordination.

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

