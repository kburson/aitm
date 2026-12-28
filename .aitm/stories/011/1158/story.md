---
{
  "blocked-by": [
    68
  ],
  "blocking": [
    69,
    71
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/2026-12-11-1158-laptop-timing-design.md",
    "plan/2026-12-11-1158-laptop-timing.md",
    "plan/2026-12-12-1158-reference-laptop-qualification.json",
    "plan/2026-12-12-1158-reference-laptop-qualification.md",
    "plan/2026-12-12-1158-reference-laptop-requalification.json",
    "plan/2026-12-12-1158-reference-laptop-requalification.md",
    "plan/pr-1160-candidate.json",
    "plan/pr-1160-hosted-pass.json",
    "plan/pr-1160-laptop-load-diagnostic.json",
    "plan/pr-1160-reference-attempt-1.json",
    "plan/pr-1160-reference-attempt-2.json",
    "plan/reference-transition-spike.json",
    "plan/reviews/2026-12-11-exact-review.md",
    "plan/reviews/2026-12-11-first-review.md",
    "plan/reviews/2026-12-12-1158-exact-source-review-05f63ff9.md",
    "plan/reviews/2026-12-12-1158-exact-source-review.md",
    "retro/2026-12-12-1158-reference-timing-closeout.md"
  ],
  "id": 1158,
  "issue": "https://github.com/kburson/aitm/issues/1158",
  "kind": "story",
  "origin": ".aitm/stories/011/1158/story.md",
  "parent": 491,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Preserve the Core laptop timing gates",
  "trips": []
}
---

# [Core] Preserve the Core laptop timing gates

[Issue](https://github.com/kburson/aitm/issues/1158)

P1/S, rank 15. #68 is delivered. This story must land before #69 rebuilds the exact wheel and enters the exact sibling source set for #71. The implementing Codex agent owns delivery and closure.

[Design](design/2026-12-11-1158-laptop-timing-design.md) · [Implementation plan](plan/2026-12-11-1158-laptop-timing.md) · [Disposable feasibility measurements](plan/reference-transition-spike.json)

[Independent design and plan acceptance](plan/reviews/2026-12-11-exact-review.md)

[Test checkpoint and candidate](plan/pr-1160-candidate.json)

The reference transition and installed read checks passed. Every guarded unit test completed in all attempts. The current laptop unit timing gate still holds this candidate. The unmodified build also missed during the diagnostic under current load. Await an available quiet window on the named laptop to rerun the unchanged fixture. [First attempt](plan/pr-1160-reference-attempt-1.json) · [Comparison](plan/pr-1160-laptop-load-diagnostic.json) · [Retry](plan/pr-1160-reference-attempt-2.json)

Exact hosted CI and Core CI passed on the recorded base and head. The laptop timing hold remains. [Hosted receipt](plan/pr-1160-hosted-pass.json)

[Reference timing closeout](retro/2026-12-12-1158-reference-timing-closeout.md).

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

