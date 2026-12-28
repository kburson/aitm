---
{
  "blocked-by": [
    673,
    677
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
  "id": 770,
  "issue": "https://github.com/kburson/aitm/issues/770",
  "kind": "story",
  "origin": ".aitm/stories/007/770/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H07 follow-up] Route signed CI candidate Git facts through the trusted adapter",
  "trips": []
}
---

# [External adapters H07 follow-up] Route signed CI candidate Git facts through the trusted adapter

[Issue](https://github.com/kburson/aitm/issues/770)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/770)

Part of #642. C05 source reconciliation found the signed CI collector still performs seven direct shell Git reads for the tested tree and control identities after the trusted bootstrap cutover.

**Interface** · Trusted CI Git candidate facts
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #673 trusted bootstrap and #677 artifact custody
**Blocks** · #695 topology reconciliation

- [ ] Route the collector's exact tested tree and six control blob identities through a typed selected TrustedGit operation. Bind the source to the required merge SHA, exact regular paths and approved trusted bootstrap authority.
- [ ] Preserve the signed subject schema, control provenance, receipt and signer workflow, checkout and external permissions. Keep workflow policy as credentialless fixtures and use a bounded offline repository witness for the new contract only where needed.
- [ ] Retire the exact seven owned shell Git fingerprints. Run focused, signed exact candidate and exact landed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:43:20Z` and the exact landed tree.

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

