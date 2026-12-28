---
{
  "blocked-by": [
    422
  ],
  "blocking": [
    516
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/comparison.json",
    "attachments/results.md",
    "attachments/trunk-rules-baseline.json",
    "plan/experiment.md",
    "plan/refinement.md",
    "plan/reviews/grok-results.md",
    "plan/reviews/grok-round-1.md",
    "plan/reviews/grok-round-2.md",
    "retro/sign-off.md"
  ],
  "id": 423,
  "issue": "https://github.com/kburson/aitm/issues/423",
  "kind": "spike",
  "origin": ".aitm/stories/004/423/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Validate TIA selection against full-suite runs",
  "trips": []
}
---

# [Spike] Validate TIA selection against full-suite runs

[Issue](https://github.com/kburson/aitm/issues/423)

[GitHub issue #423](https://github.com/kburson/aitm/issues/423)

## Question

How reliably does Test Impact Analysis identify and run the smallest defensible set of tests for representative changes, and what time does it save?

Use #422 as the timing and coverage baseline. Exercise the suite-level selector and the hosted advisory path independently from the current required PR path map.

## Evidence to deliver

- Use matched candidates for a leaf module, transitive import, shared fixture/config, docs only, test add/rename/delete, and an unresolved or dynamic dependency. Record the independently expected affected suites and any justified full-fallback cases before observing results.
- For each candidate, compare TIA's reason, predicted suites and exact executed test IDs with an independently run full-suite oracle for that same candidate. Include reversible seeded behavioral regressions to test whether selected runs catch failures. Verify the seed appears in the oracle before counting it.
- Report missed failing node IDs, outcome mismatches on overlapping tests, excess suites and node IDs relative to the predeclared oracle, safe fallbacks, selection and execution wall time, and the fraction of the full inventory executed. Record source, host, commands, run IDs and artifacts. An ambiguous or flaky oracle is inconclusive.
- State the selectors, scenarios and runtime behavior covered by the evidence. Keep policy and the required PR gate outside the experiment.

Use the exact delivered #422 tree as the baseline. The original draft #424 was merged for #422. The replacement experiment draft closed unmerged after verification.

Experiment workspace: [draft PR #425](https://github.com/kburson/aitm/pull/425).

## Outcome

[Results and receipts](attachments/results.md) · [Grok plan review](plan/reviews/grok-round-2.md) · [Grok results review](plan/reviews/grok-results.md) · [Sign-off](retro/sign-off.md).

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

