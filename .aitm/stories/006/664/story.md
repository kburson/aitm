---
{
  "blocked-by": [
    658,
    661,
    752
  ],
  "blocking": [
    695
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 664,
  "issue": "https://github.com/kburson/aitm/issues/664",
  "kind": "story",
  "origin": ".aitm/stories/006/664/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F08] Qualify planned portable filesystem behavior on Windows",
  "trips": []
}
---

# [External adapters F08] Qualify planned portable filesystem behavior on Windows

[Issue](https://github.com/kburson/aitm/issues/664)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/664)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Windows filesystem
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · F01, F05

## Scope

Add capability-selected portable filesystem contracts for the supported installed effort CLI path. Native custody and watch capability remain explicitly unavailable where unsupported.

Primary locations: docs/platform-requirements.md, .github/workflows/effort-windows.yml, packages/aitm-usage/tests/test_effort_pinned_report.py.

## Acceptance

- [ ] Run on Windows with NTFS case/byte expectations, no weakened safe-IO guarantees, and exact LF byte output through the installed command.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:57:50Z` and the exact landed tree.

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

