---
{
  "blocked-by": [
    752
  ],
  "blocking": [
    694
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 786,
  "issue": "https://github.com/kburson/aitm/issues/786",
  "kind": "story",
  "origin": ".aitm/stories/007/786/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C04 prerequisite] Calibrate Windows Git descendant process accounting",
  "trips": []
}
---

# [External adapters C04 prerequisite] Calibrate Windows Git descendant process accounting

[Issue](https://github.com/kburson/aitm/issues/786)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/786)

Part of #642 and prerequisite for #694. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #752

## Scope

Calibrate a Windows observer scoped to the process tree that it launches for the existing installed-wheel/NTFS witness. Account for Git and Git helper image identities, test phases, rejected starts and late descendants independently of inherited Git tracing. Preserve the unchanged portable contract and avoid administrative or host-wide observation.

## Acceptance

- [ ] Calibrate on Windows with selected Git and an environment-scrubbing child, separate non-Git process, refused execution and late descendant. Identify launches from process images and fail closed on incomplete identity, lifetime or phase evidence.
- [ ] Run the existing exact Windows installed-wheel/NTFS witness under the calibrated observer. Record phase counts, versions and executable identities. Keep #694 thresholds unchanged and output no raw argv or credentials.
- [ ] Verify independently reviewed signed candidate and its exact landed Windows run.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:53:27Z` and the exact landed tree.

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

