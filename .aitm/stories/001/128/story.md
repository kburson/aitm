---
{
  "blocked-by": [
    127,
    304
  ],
  "blocking": [
    129
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 128,
  "issue": "https://github.com/kburson/aitm/issues/128",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M18] Native macOS qualification",
  "trips": []
}
---

# [M18] Native macOS qualification

[Issue](https://github.com/kburson/aitm/issues/128)

[GitHub issue #128](https://github.com/kburson/aitm/issues/128) · [Parent #100](../100/story.md) · [Accepted plan leaf M18](../100/plan/multi-project-usage-monitor-implementation-plan.md#m18-controlled-macos-qualification)

**Required predecessors** [M17 #127](../127/story.md).

Apply the accepted plan’s [legacy command surface after adoption](https://github.com/kburson/aitm/blob/be326aa06bbf0180969ecadb8df74cf4a37a62c4/.aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md#legacy-command-surface-after-adoption).

Use the complete [NA-1 acceptance case](https://github.com/kburson/aitm/blob/be326aa06bbf0180969ecadb8df74cf4a37a62c4/.aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md#native-acceptance-case-na-1).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M18. Controlled macOS qualification

**Files** Extend `S/qualification.py`, `T/test_activation_receipt.py` and `README.md`. Retain sanitized evidence outside the product checkout until the declared delivery step.

- [ ] Add receipt validation `test_monitor_mac_receipt_requires_exact_provider_and_service_proof`. It rejects wrong builds, insufficient overlap, a stale heartbeat, missing production scope-carrier proof or any missing NA-1 outcome. Run red, implement and run green with the activation and installer tests.
- [ ] Run on an isolated candidate with actual Codex Desktop and Grok Build CLI with the separately observed negative Claude source. Run NA-1 and the exact legacy marker invocation against adopted state. Verify a parked resume with two distinctly story-bound Grok turns through production admission, late writes, a separately eligible hookless Grok completion counted once in its interval without a story, fork overlap and the exact excluded Claude target case from amended NA-1, one LaunchAgent, crash catch-up and fixed #83 export parity. Keep private raw traces and publish only a sanitized receipt. Commit M18.

Require the exact-build sanitized negative Claude refusal and isolation evidence in the macOS receipt. The admitted allowlist has no Claude tuple. Preserve all other controlled macOS qualification requirements.

#304 supplies the isolated issuer's host executable and current authorization evidence. #128 owns the final native macOS installation, target acceptance and signed catalog. [Qualified-cost R2](https://github.com/kburson/aitm/blob/47228b4bdace19f25627814cd50b1664342bcca8/.aitm/stories/001/100/plan/2026-11-14-100-qualified-cost-acceptance-r2.md) governs the controlled qualification matrix. [Issuer amendment](https://github.com/kburson/aitm/blob/79aecafe17c5dc0417fd00c2ecd37cdfe3651d58/.aitm/stories/003/303/plan/2026-11-14-303-isolated-source-issuer-amendment.md).

## Disposition

**Not delivered.** Advertised macOS session-route qualification carries forward in #457. The integrated background monitor qualification is retired.

GitHub closed this issue as Not planned and Project 24 records the terminal state as Done. [Approved #455 assessment](../../004/455/attachments/100-child-assessment.md) · [Successor epic #456](https://github.com/kburson/aitm/issues/456).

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

