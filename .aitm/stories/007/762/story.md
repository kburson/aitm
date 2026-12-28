---
{
  "blocked-by": [
    668
  ],
  "blocking": [
    695,
    777
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 762,
  "issue": "https://github.com/kburson/aitm/issues/762",
  "kind": "story",
  "origin": ".aitm/stories/007/762/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H02 follow-up] Route live CI incident and advisory evidence through typed REST",
  "trips": []
}
---

# [External adapters H02 follow-up] Route live CI incident and advisory evidence through typed REST

[Issue](https://github.com/kburson/aitm/issues/762)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/762)

Part of #642 and the accepted external-interface contract. A source audit after #668 found live CI advisory and incident intake still construct the legacy verifier GitHub command path instead of the typed evidence adapter.

**Interface** · CI incident/advisory GitHub REST reads
**Estimate** · 3 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #668 typed evidence REST
**Blocks** · #695 integration topology reconciliation

- [ ] Route live `tools/ci/ci_advisory.py` and `tools/ci/ci_incident.py` reads through the selected typed evidence REST boundary. Reuse typed resource, pagination and archive operations and add narrowly scoped operations only where missing. Keep incident and advisory policy, readback, and provenance handling outside transport.
- [ ] Verify live-entrypoint composition with credentialless transport fixtures. Preserve exact repository and provider response validation, archive custody, stale/current decisions, pagination completeness and refusal outcomes. Perform no live mutations or new credentialed test calls.
- [ ] Identify any still-needed legacy verifier command usage separately. Run focused normalized results, signed candidate CI and exact landed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:48:15Z` and the exact landed tree.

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

