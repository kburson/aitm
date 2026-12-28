---
{
  "blocked-by": [
    117
  ],
  "blocking": [
    118,
    194,
    335
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-11-10-182-m07c-launcher-split-r1.md",
    "plan/2026-11-10-182-m07c-launcher-split.md",
    "plan/2026-11-10-182-m07c-split-receipt.json",
    "plan/2026-11-10-182-pickup-review-r1.md",
    "plan/2026-11-10-182-pickup-review-r2.md",
    "plan/2026-11-10-182-scope-command-admission-held-r1.md",
    "plan/2026-11-10-182-scope-command-admission-plan.md",
    "plan/2026-11-10-182-target-refresh-confirm.md",
    "plan/2026-11-10-182-target-refresh-review.md",
    "plan/2026-11-10-182-target-refresh.md",
    "plan/adoption-replay-hosted-ci-receipt.json",
    "plan/delivery-checklist.md",
    "plan/hosted-ci-receipt.json",
    "plan/post-ci-source-review.md",
    "plan/source-review-attempt-1.md",
    "retro/2026-11-10-182-coordinator-retrospective.md",
    "retro/2026-11-10-182-legacy-implementer-retrospective.md",
    "retro/2026-11-10-182-native-implementer-retrospective.md"
  ],
  "id": 182,
  "issue": "https://github.com/kburson/aitm/issues/182",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M07b] Scope command admission and legacy compatibility",
  "trips": []
}
---

# [M07b] Scope command admission and legacy compatibility

[Issue](https://github.com/kburson/aitm/issues/182)

[GitHub issue #182](https://github.com/kburson/aitm/issues/182) · [Parent Epic #100](../100/story.md) · [M07a #117](../117/story.md) · [Dependent #118](../118/story.md)

Implement the producer and legacy compatibility half of the accepted M07 requirement. The [reviewed split](../117/plan/2026-11-10-117-m07-split.md) records the inherited command, receipt, owner, and installed launcher constraints. #117 must close before this leaf can enter Develop. Obtain the applicable exact design, Refine estimate, plan and JIT within the four-hour implementation cap. Keep the scope command and installed invocation tests in the leaf's delivery evidence.

Both producer routes require the admitted monitor consumer before acknowledging a queue write. Preserve existing legacy grammar, exact UUID and receipts, and pre-adoption behavior. Cover the session memo adoption race, the mixed scope/control queue and the new verified native grammar. The [independent pickup](plan/2026-11-10-182-pickup-review-r2.md) approved moving both installed launcher variants to [M07c #194](../194/story.md). [Split receipt](plan/2026-11-10-182-m07c-split-receipt.json). M11 owns runtime retirement and M16 owns legacy adoption and cutover.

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

