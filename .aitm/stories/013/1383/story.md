---
{
  "blocked-by": [
    1382
  ],
  "blocking": [
    257,
    259,
    1241
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/direct-ci.md",
    "plan/direct.md",
    "plan/hosted.md",
    "plan/release-ci.md",
    "plan/reviews/direct-code.md",
    "plan/reviews/hosted-code.md",
    "plan/reviews/hosted.md",
    "retro/hosted.md"
  ],
  "id": 1383,
  "issue": "https://github.com/kburson/aitm/issues/1383",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md",
  "parent": 1171,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Qualify hosted refresh and recovery",
  "trips": []
}
---

# Qualify hosted refresh and recovery

[Issue](https://github.com/kburson/aitm/issues/1383)

Parent #1171 · Rank 55 within parent · 3.5 estimated agent-hours · P2

Direct prerequisites — #1382. Parent admission also applies.

## Acceptance criteria

- [x] Exercise approved manual dispatch with two distinct authorized snapshots. Verify changed pin and digest, UTC cutoff and stale indication, coverage and local continuity. Independently check direct and alternate paths and cached responses.
- [x] Fail a refresh, supersede another, recover after interruption and prove last-good readback only while still authorized. On narrowing or revocation withdraw ineligible artifacts and pointers and verify origin behavior. Public copies cannot be recalled. No restoration of revoked data.
- [x] Retain deployment, readback and recovery evidence with source and artifact identities. #1241 then repeats its D8 controls on the approved route, synthetic first, with separate approval for graph fields and hosted release. Preserve the complete #1241 acceptance including indirect disclosure, audience change and failed refresh tests.

Retain the [original #258 acceptance](https://github.com/kburson/aitm/blob/eed2a042cc142e8a4b8707a8cf192bec1d20864f/.aitm/stories/002/258/story.md). No real publication follows from this plan.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)

## Refinement · 2026-12-21

#1171 Dev, first eligible product epic at rank 345. This is its next open child at rank 55. #1382 is closed and its hosted snapshot is the reference. No active blocker. Native admission clear. The owner requested local qualification before publication. Retain all hosted acceptance criteria. Scope a second private pin of the same selection and test both authorized fallback and withdrawal. A release decision, hosted implementation and independent live verification are still required. No work on #1241.

Retain 3.5 estimated agent-hours pending the local checkpoint. Codex owns implementation and eventual closure. No live dispatch, publication, PR or credential changes during this stage.

## Local checkpoint

Private rehearsal passed for changed snapshots, failure, supersession, restart, withdrawal, cache revalidation, coverage and local fallback. Fresh cached copies may outlive origin withdrawal. Hosted acceptance remains open. Hold in Dev pending the owner decision. No publication.

## Hosted checkpoint

The owner approved publication of the exact locally verified candidate and the hosted refresh and recovery tests. The local hold above records the prior checkpoint. No expansion of the dataset, fields, audience or route. Review dispatch, recovery and withdrawal before development. Codex owns delivery and closure.

[Hosted delivery checklist](plan/delivery-checklist.md)

## Delivered

[PR #1391](https://github.com/kburson/aitm/pull/1391) and [PR #1393](https://github.com/kburson/aitm/pull/1393) merged and [hosted acceptance](retro/hosted.md) passed. GitHub closed completed, Project 24 Done and Delivered, rank 55 under #1171. Actual coverage partial. No subsequent pickup.

## Agent Cost

Partial coverage. Grok receipts report uncached input separately, and total tokens equal cached input plus new input plus output. Output includes reasoning. No reliable Codex turn split, implementation clock or verified billed cost is available. The subtotal covers only the listed review turns. Do not add the individual review records again.

| Agent activity | Cached input tokens | New input tokens | Output tokens | Provider-reported USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex · delivery turns | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · Local plan 1 | 9728 | 11050 | 2428 | 0.01412088 | Unknown |
| Grok 4.7 · Local plan 2 | 9728 | 11315 | 3393 | 0.01626968 | Unknown |
| Grok 4.7 · Local plan 3 | 1536 | 19734 | 5985 | 0.02588964 | Unknown |
| Grok 4.7 · Local plan 4 | 1536 | 20142 | 3727 | 0.02156076 | Unknown |
| Grok 4.7 · Local plan 5 | 9728 | 11402 | 3944 | 0.01745288 | Unknown |
| Grok 4.7 · Local plan 6 | 9728 | 11974 | 7115 | 0.02431068 | Unknown |
| Grok 4.7 · Hosted plan 1 | 2304 | 18911 | 6094 | 0.02568292 | Unknown |
| Grok 4.7 · Hosted plan 2 | 1280 | 20480 | 11544 | 0.03769376 | Unknown |
| Grok 4.7 · Hosted plan 3 | 9728 | 12082 | 5227 | 0.0205326 | Unknown |
| Grok 4.7 · Hosted plan 4 | 1536 | 20118 | 5211 | 0.0245718 | Unknown |
| Grok 4.7 · Hosted plan 5 | 1152 | 20507 | 4970 | 0.0242794 | Unknown |
| Grok 4.7 · Hosted SAR/XPR | 2304 | 35420 | 32777 | 0.09134236 | Unknown |
| Grok 4.7 · Direct amendment 6 | 9728 | 12197 | 5607 | 0.021386 | Unknown |
| Grok 4.7 · Direct SAR/XPR | 1536 | 34615 | 14255 | 0.05287952 | Unknown |
| Known review subtotal | 71552 | 259947 | 112277 | 0.41797288 | Unknown |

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
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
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
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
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
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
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

