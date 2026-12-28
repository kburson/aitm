---
{
  "blocked-by": [
    429
  ],
  "blocking": [
    431
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/independent-evidence-review.md",
    "attachments/xpr-turn-receipt.json",
    "attachments/xpr-turn-results.md",
    "retro/sign-off.md"
  ],
  "id": 430,
  "issue": "https://github.com/kburson/aitm/issues/430",
  "kind": "spike",
  "origin": ".aitm/stories/004/430/story.md",
  "parent": 426,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Qualify a callable result-and-usage turn for each XPR provider",
  "trips": []
}
---

# [Spike] Qualify a callable result-and-usage turn for each XPR provider

[Issue](https://github.com/kburson/aitm/issues/430)

[GitHub issue #430](https://github.com/kburson/aitm/issues/430)

Research parent: #426.

Start after #429 has recorded its findings.

## Question

For each cross-provider headless XPR harness, can an orchestrator request exactly one turn through a supported API, SDK, or structured CLI interface and receive the review result plus settled usage for that same turn?

## Experiment

Probe the route used or usable by XPR for Codex, Claude Code, and Grok Build. Send two requests to a persistent review session and correlate each outcome with provider evidence using verified session and turn identities. Test reused sessions, cumulative deltas, terminal usage after result text, model or cache-specific fields, and a failed or interrupted turn. Record whether the usage arrives in the same response, a terminal event, or a separately correlated lookup. Evaluate alternate API-key routes separately when their accounting or entitlements differ from the actual headless harness.

Deliver the smallest callable contract and a pass, unsupported, or inconclusive result per provider and route. Preserve the original provider units and evidence basis.

## Additional controls from #426

- Exercise the actual native headless XPR route and record version, surface, authentication and billing mode. Use a small route adapter and treat an API-key alternative as a separate evidence row.
- For two turns sharing one reviewer session, verify the native identity of each result and its usage. Test a result that appears before usage, then correlate a terminal event or exact lookup without requesting another model turn. Reconcile cumulative counters where applicable and disclose any aggregation that cannot be split safely.
- Preserve native units, cache categories, and whether the usage includes nested work. Distinguish measured usage, provider-reported cost indicators or verified charges, API-equivalent estimates, and pending or unavailable evidence. Record the smallest per-route capture contract and its coverage boundaries.

## Results

[Research findings](attachments/xpr-turn-results.md) · [Sanitized receipt](attachments/xpr-turn-receipt.json) · [Independent evidence review](attachments/independent-evidence-review.md).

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

