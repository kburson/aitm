---
{
  "blocked-by": [
    352
  ],
  "blocking": [
    355
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-16-354-delivered-cli-probe.json",
    "attachments/2026-11-16-354-local-report-probe.json",
    "attachments/timing/2026-11-16-verified-delivery-354.json",
    "plan/2026-11-16-354-develop-checkpoint.md",
    "plan/2026-11-16-354-trusted-pr-verifier.json",
    "plan/2026-11-16-354-verified-delivery.json",
    "plan/2026-11-16-354-working-tree-obligations-plan.md",
    "plan/2026-11-19-354-post-supervisor-findings.md",
    "plan/2026-11-19-354-post-supervisor-requalification.md",
    "plan/closure-receipt.json",
    "plan/reviews/2026-11-16-354-plan-sar.md",
    "plan/reviews/2026-11-16-354-source-review-round-1.md",
    "plan/reviews/2026-11-16-354-source-review-round-2.md",
    "plan/reviews/2026-11-19-354-post-supervisor-assignment-review.md",
    "plan/reviews/plan/2026-11-16-2026-11-16-354-working-tree-obligations-plan-review-f07dbc2d2f9b704a70c2cb872586d1dc/review-f07dbc2d2f9b704a70c2cb872586d1dc-author-response-1.md",
    "plan/reviews/plan/2026-11-16-2026-11-16-354-working-tree-obligations-plan-review-f07dbc2d2f9b704a70c2cb872586d1dc/review-f07dbc2d2f9b704a70c2cb872586d1dc-review-manifest.md",
    "plan/reviews/plan/2026-11-16-2026-11-16-354-working-tree-obligations-plan-review-f07dbc2d2f9b704a70c2cb872586d1dc/review-f07dbc2d2f9b704a70c2cb872586d1dc-reviewer-response-1.md",
    "plan/reviews/plan/2026-11-16-2026-11-16-354-working-tree-obligations-plan-review-f07dbc2d2f9b704a70c2cb872586d1dc/review-f07dbc2d2f9b704a70c2cb872586d1dc-reviewer-response-2.md",
    "retro/2026-11-16-354-delivery.md"
  ],
  "id": 354,
  "issue": "https://github.com/kburson/aitm/issues/354",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 351,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Report the affected tests for the working tree",
  "trips": []
}
---

# Report the affected tests for the working tree

[Issue](https://github.com/kburson/aitm/issues/354)

[GitHub issue #354](https://github.com/kburson/aitm/issues/354) · [Parent #351](../351/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 460. Priority P2. Size S.

Report the tests affected by the current uncommitted working tree.

## Development

Implement the accepted receipt from #352. An agent can read the report before commit. The report executes no tests. The hosted pull-request path map stays as #344 delivered it.

Stay blocked until #352 is accepted. When that receipt says no trustworthy list can be named, record that result in this story and stop.

## Bound

This story delivers the report. It does not run the tests. Running them is #355, which also waits on #353.

## Implementation planning

#352 is accepted and closed. [Implementation plan](plan/2026-11-16-354-working-tree-obligations-plan.md) · [Plan SAR](plan/reviews/2026-11-16-354-plan-sar.md).

## Develop

Opus 5.5 at high effort accepted the exact implementation plan in round two after five findings were resolved. Develop starts on `codex/354-working-tree-report`. #355 remains blocked by #354. [XPR manifest](plan/reviews/plan/2026-11-16-2026-11-16-354-working-tree-obligations-plan-review-f07dbc2d2f9b704a70c2cb872586d1dc/review-f07dbc2d2f9b704a70c2cb872586d1dc-review-manifest.md) · [Final reviewer verdict](plan/reviews/plan/2026-11-16-2026-11-16-354-working-tree-obligations-plan-review-f07dbc2d2f9b704a70c2cb872586d1dc/review-f07dbc2d2f9b704a70c2cb872586d1dc-reviewer-response-2.md).

[Implementation and local proof](plan/2026-11-16-354-develop-checkpoint.md).

## Hosted validation

[PR #367](https://github.com/kburson/aitm/pull/367) runs the canonical CI workflow on initial head `37121ba4783119839313da107a3c1e61d0d0a1e8`. Exact local suite replay and independent review accompany the hosted check.

The refreshed candidate documents `-B` for read-only startup and validates comment suffixes incrementally. Red tests reproduced startup writes and exposed the missing bounded-memory validation. Replacement head `4770d3259d7c4c8db5aaffb0eda9109ae4c65ea3` is in Test.

[Initial independent review](plan/reviews/2026-11-16-354-source-review-round-1.md) · [Replacement source PASS](plan/reviews/2026-11-16-354-source-review-round-2.md). Both locked local runs passed 92 tests. Ruff check and format check passed.

[Hosted run 43982501522](https://github.com/kburson/aitm/actions/runs/43982501522) passed. The [trusted verifier](plan/2026-11-16-354-trusted-pr-verifier.json) authenticated exact head, base, tested merge and reviewed tree.

## Verified delivery

The reviewed tree landed on trunk and passed the fresh CLI probe and trunk CI. [Verified delivery receipt](plan/2026-11-16-354-verified-delivery.json) · [Signed retrospective](retro/2026-11-16-354-delivery.md) · [Live CLI probe](attachments/2026-11-16-354-delivered-cli-probe.json).

## Closure

GitHub is Closed as Completed and Project 24 shows Done / Delivered. #355 can proceed to its own planning and execution qualification. [Closure receipt](plan/closure-receipt.json).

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

