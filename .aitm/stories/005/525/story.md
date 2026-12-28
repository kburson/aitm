---
{
  "blocked-by": [
    72
  ],
  "blocking": [
    522,
    1178,
    1192
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/reviews.md",
    "plan/source.md",
    "retro/2026-12-14-delivery.md",
    "retro/checks.json",
    "retro/final-verifier.json",
    "retro/live.json",
    "retro/post.json",
    "retro/qualification.md",
    "retro/reviews.md"
  ],
  "id": 525,
  "issue": "https://github.com/kburson/aitm/issues/525",
  "kind": "story",
  "origin": ".aitm/stories/005/524/design/github-extension-design.md",
  "parent": 524,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M2] Qualify read-only legacy source access for M7",
  "trips": []
}
---

# [M2] Qualify read-only legacy source access for M7

[Issue](https://github.com/kburson/aitm/issues/525)

**Done** · [Delivery evidence and Agent Cost](retro/2026-12-14-delivery.md). Earlier backlog status below is historical.

[#525](https://github.com/kburson/aitm/issues/525) · Parent [#524](https://github.com/kburson/aitm/issues/524) · Backlog

**Blocked by:** [#72](https://github.com/kburson/aitm/issues/72)

**Blocking:** [#522](https://github.com/kburson/aitm/issues/522)

Deliver the bounded read-only GitHub source adapter and capability proof required by #522. Consume released Core #72. Expose approved legacy issue and Timing Log evidence reads with canonical repository identity, cutoff, stable IDs, pagination and typed incomplete/unavailable results. M7 owns the full crawl and corpus normalization.

## Acceptance criteria

- [ ] Qualify an installed source-only adapter with a pinned multi-page fixture. Exercise wrong repository, missing page, stale cursor, rate limit and permission failure. Verify incomplete and unavailable results stay distinct from an empty result.
- [ ] Against the configured legacy repository, verify a bounded authorized read of representative issue metadata and Timing Log evidence. Retain scoped source IDs, cutoff, pagination/readback evidence and digests. Use only the authorized read surface.
- [ ] Publish the versioned interface and sanitized capability receipt that #522 can consume. Export enough provenance for exact replay or a visible incomplete disposition.
- [ ] The installed source capability can qualify without Project, hosted PR writes, rulesets, M3, or closure of the parent epic.

Proposed estimate **3.75 implementation agent-hours**, size **S**. This covers the narrow read contract, fixture and live receipt. Further legacy fields or the full history scan belong to a separate reviewed scope.

[M2 design and source handoff](../524/design/github-extension-design.md#read-only-source-access-for-m7).

## Reviewed independent landing and M7 intake

Qualify and land the source-only capability and exact compatible wheel independently after #72. M7 #522 checks its release and qualified live receipt before corpus capture. Use a versioned selection predicate with fixture and approved bounded live input so qualification does not wait for M7 policy. [Reviewed M2 handoff](https://github.com/kburson/aitm/blob/4db85c4b31b8a091716bc97303cb3538a31a2a57/.aitm/stories/005/524/design/github-extension-design.md#delivery-handoff-and-sequencing).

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

