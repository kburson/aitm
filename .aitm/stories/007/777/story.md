---
{
  "blocked-by": [
    668,
    762
  ],
  "blocking": [
    695,
    795,
    819
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 777,
  "issue": "https://github.com/kburson/aitm/issues/777",
  "kind": "story",
  "origin": ".aitm/stories/007/777/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H02 follow-up] Route CI repair evidence through typed REST",
  "trips": []
}
---

# [External adapters H02 follow-up] Route CI repair evidence through typed REST

[Issue](https://github.com/kburson/aitm/issues/777)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/777)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #762, #668

## Scope

Replace legacy endpoint strings used to authenticate a nominated repair with the existing typed evidence client. Bind protected planning, exact ancestry, Git objects, and merged PR readback. Keep trust decisions and incomplete, wrong ancestry, or custody outcomes fake-backed. Use credentialless request/response replay at the existing adapter. No authorization to exercise live fixtures.

## Acceptance

- [ ] Retire the exact legacy calls in this scope and preserve existing caller and refusal behavior.
- [ ] Demonstrate the external operation through the production adapter, with named fake successors for any moved workflow assertions.
- [ ] Independently review the exact candidate and verify hosted CI and the landed trunk revision.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:51:46Z` and the exact landed tree.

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

