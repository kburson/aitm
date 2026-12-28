---
{
  "blocked-by": [
    668,
    671,
    673
  ],
  "blocking": [
    696
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-03-675-676-same-account-qualification.md",
    "plan/rest-final-qualification.md",
    "plan/rest-same-account-evidence.md",
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 675,
  "issue": "https://github.com/kburson/aitm/issues/675",
  "kind": "story",
  "origin": ".aitm/stories/006/675/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H09] Qualify authenticated REST and advisory operations",
  "trips": []
}
---

# [External adapters H09] Qualify authenticated REST and advisory operations

[Issue](https://github.com/kburson/aitm/issues/675)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/675)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub REST live
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H02, H05, H07

## Scope

Use the existing account’s authenticated GitHub CLI with explicitly approved private disposable fixtures to qualify pagination, archives and required advisory update/readback.

Primary locations: tools/ci GitHub REST adapter and dedicated qualification entry point.

## Acceptance

- [x] Assert actual authenticated read and permission/missing-resource outcomes and safe restore of any approved preexisting write target. Block execution on missing prerequisites.
- [x] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

## Live qualification

The complete live REST probe passed under the existing account, including advisory mutation, restoration and a real authenticated repository-policy HTTP 403. Independent review accepted the exact tested source tree. [Live qualification receipt](plan/rest-final-qualification.md).


[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-04T01:32:32Z` and the exact landed tree.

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

