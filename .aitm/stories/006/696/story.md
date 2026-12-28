---
{
  "blocked-by": [
    675,
    676,
    689,
    695
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/corrected-test.md",
    "plan/source-review.md",
    "retro/delivery.md"
  ],
  "id": 696,
  "issue": "https://github.com/kburson/aitm/issues/696",
  "kind": "story",
  "origin": ".aitm/stories/006/696/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C06] Publish external runtime qualification coverage",
  "trips": []
}
---

# [External adapters C06] Publish external runtime qualification coverage

[Issue](https://github.com/kburson/aitm/issues/696)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/696)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 2.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H09, H10, R11, C05

## Scope

Publish exact supported runtime, transport and host evidence by adapter operation, including clearly marked fixture-only capabilities.

Primary locations: docs/platform-requirements.md, docs/ci.md.

## Acceptance

- [x] Verify authenticated GitHub evidence and host CI receipts. Scheduled/live authorization belongs to its approved target. This completion story remains blocked while required live evidence is missing.
- [x] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [x] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

## Readiness

The live [REST](../675/plan/rest-final-qualification.md) and [GraphQL](../676/plan/graphql-same-account-evidence.md) probes passed under the existing account. GraphQL #676 and the provider-client witness #689 are Done. REST #675 passed independent review, signed candidate CI and exact trunk CI and is Done. The shared disposable GitHub fixture has been deleted and both sanitized receipts remain available. Suite reconciliation #695 and the C04 Git process qualification #694 are Done. The accepted live REST and GraphQL receipts and the existing host CI receipts satisfy the evidence prerequisites.

[Deferred platform validation and receipt policy](../694/plan/deferred-platform-validation.md).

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

