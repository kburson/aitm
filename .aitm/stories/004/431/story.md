---
{
  "blocked-by": [
    430
  ],
  "blocking": [
    433,
    434
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/independent-evidence-review.md",
    "attachments/xpr-delivery-receipt.json",
    "attachments/xpr-delivery-results.md",
    "retro/sign-off.md"
  ],
  "id": 431,
  "issue": "https://github.com/kburson/aitm/issues/431",
  "kind": "spike",
  "origin": ".aitm/stories/004/431/story.md",
  "parent": 426,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Deliver a usage receipt with every headless XPR turn",
  "trips": []
}
---

# [Spike] Deliver a usage receipt with every headless XPR turn

[Issue](https://github.com/kburson/aitm/issues/431)

[GitHub issue #431](https://github.com/kburson/aitm/issues/431)

Research parent: #426.

Start after #430 has recorded its findings.

## Question

Can the existing XPR handoff carry a machine-produced receipt back to the orchestrator for every reviewer turn and keep that cost distinct from the orchestrator's own work?

## Experiment

Request usage explicitly in each XPR handoff. Using the routes qualified by the prior spikes, run a real two-round headless XPR and exercise each supported provider as reviewer. The reviewer harness or its session-owned launcher attaches settled usage to the turn result. Bind the receipt to story, run, attempt, review, round, and verified provider turn. If measurement arrives after the text, verify delivery as a correlated completion rather than invoking the reviewer again. Replay one delivery and exercise one interrupted or unmeasurable turn. Verify the result remains usable, the cost appears once when evidenced, and gaps stay visible. Demonstrate a story subtotal with a separate orchestrator line.

Deliver sanitized handoff evidence, a receipt example, and a summary of provider-specific limitations to inform the research epic's strategy decision.

## Additional controls from #426

- Exercise an interactive orchestrator and an independent reviewer on a different provider's native headless harness in a real two-round XPR handoff. Exercise each qualified reviewer route and check that the same receipt contract also works with a single-provider configuration.
- Correlate story, run, phase, attempt, review and round with the native turn. Deliver one receipt after the review text, replay a delivery, distinguish it from a genuine retry, and reconcile one interrupted or unmeasurable turn. Verify that the review remains usable and pending or missing cost stays visible.
- Report orchestrator and reviewer contributions against the same story. Verify late or replayed delivery enriches the original turn once. When only an inclusive provider total is available, preserve its coverage so child detail plus the aggregate cannot inflate the subtotal. Hand the receipt contract and remaining gaps to #433 for multi-story trails.

## Results

[Research findings](attachments/xpr-delivery-results.md) · [Sanitized receipt](attachments/xpr-delivery-receipt.json) · [Independent evidence review](attachments/independent-evidence-review.md).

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

