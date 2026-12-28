---
{
  "blocked-by": [
    647
  ],
  "blocking": [
    694,
    782
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 755,
  "issue": "https://github.com/kburson/aitm/issues/755",
  "kind": "story",
  "origin": ".aitm/stories/007/755/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C04 prerequisite] Calibrate Linux Git process accounting on an isolated runner",
  "trips": []
}
---

# [External adapters C04 prerequisite] Calibrate Linux Git process accounting on an isolated runner

[Issue](https://github.com/kburson/aitm/issues/755)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/755)

Part of #642 and its accepted external-interface contract. The #627 historical Git process receipts are available, but the collector and Linux bootstrap source are absent from the retained artifacts. #694 needs a reproducible, fail-closed observer as an input.

**Interface** · Linux Git process observation
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #647 external-call ownership guard
**Blocks** · #694 aggregate Git qualification

- [ ] Create a small calibratable observer for a disposable Linux test command. Observe actual successful Git process executions by selected binary identity and descendant lifecycle from collection/setup through teardown/drain. Keep existing containment and host permissions.
- [ ] Prove absolute selected Git is observed after a child strips tracing environment variables. Distinguish a failed exec and a non-Git process. Reject truncated, unattributed or otherwise insufficient traces. Keep raw arguments and credentials out of durable receipts.
- [ ] Bind the normalized receipt to the source, host and selected binary, and distinguish test phases, named witness, exits and unknown observations. Prove the observer on an exact Linux candidate, including the required native containment probe where supported.
- [ ] Keep lane selection, aggregate budget enforcement and macOS/Windows observation qualification in #694. Run exact-candidate CI and verify the landed source.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:04:58Z` and the exact landed tree.

<details><summary>State history</summary>

```json
[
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

