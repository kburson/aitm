---
{
  "blocked-by": [
    648,
    650
  ],
  "blocking": [
    694,
    802,
    828
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 781,
  "issue": "https://github.com/kburson/aitm/issues/781",
  "kind": "story",
  "origin": ".aitm/stories/007/781/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C04 prerequisite] Reduce repeated Core Git repository discovery",
  "trips": []
}
---

# [External adapters C04 prerequisite] Reduce repeated Core Git repository discovery

[Issue](https://github.com/kburson/aitm/issues/781)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/781)

Part of #642 and prerequisite for #694. Pair with the [accepted design and reviewed plan](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #648, #650

## Scope

The selected Core Git adapter launches separate subprocesses to resolve common directory and object format for each Repository. Request both metadata values in one selected Git invocation while preserving literal branch validation, SHA-1 and supported SHA-256 lengths, linked-worktree identity, and unusual directory spelling. Audit caller and fake compatibility. This reduces repeated setup starts shared by the G01/G02/G03/G04/G11 witnesses. The full witness and matrix process budgets remain owned by #694.

## Acceptance

- [ ] Retain explicit selected Git and linked-worktree and object-format support. Preserve failure behavior and validate malformed replies without launching Git in workflow tests.
- [ ] Observe the prior and new Git process count across existing native fixture phases and descendants, without splitting or dropping assertions.
- [ ] Independently review and verify signed candidate, native gates and exact trunk.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:12:14Z` and the exact landed tree.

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

