---
{
  "blocked-by": [
    431
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/codex-review-lock-receipt.json",
    "attachments/codex-review-lock-results.md",
    "attachments/independent-evidence-review.md",
    "retro/sign-off.md"
  ],
  "id": 434,
  "issue": "https://github.com/kburson/aitm/issues/434",
  "kind": "spike",
  "origin": ".aitm/stories/004/434/story.md",
  "parent": 426,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Qualify the Codex headless AIPR review-lock path",
  "trips": []
}
---

# [Spike] Qualify the Codex headless AIPR review-lock path

[Issue](https://github.com/kburson/aitm/issues/434)

[GitHub issue #434](https://github.com/kburson/aitm/issues/434)

Research parent: #426. Follow-up to the reproducible Codex refusal in #430 and the coverage gap in #431.

## Question

Can a real Codex headless AIPR reviewer join and submit under a supported macOS permission configuration while preserving AIPR's lock ownership and process-incarnation checks? If the macOS path remains unsupported, which exact boundary must change and which native route, if any, works with equivalent authority?

## Experiment

- Reproduce the refusal with the installed AIPR and Codex versions on a disposable two-round XPR. Trace the denied boot/process identity query used by the review lock. Compare against a bounded host-side positive control. Retain the actual sandbox policy, provider authentication mode and runtime versions.
- Test documented, least-privilege routes that preserve the native Codex reviewer session and the AIPR trust boundary. Compare a scoped host/broker operation or another supported native host when available. Keep permission and platform changes visible. Do not synthesize boot identity, borrow a participant's identity, disable the sandbox, or change production AIPR in the spike.
- If a path passes admission, exercise two sealed decisions in one native reviewer session, an interrupted attempt, and replay. Correlate every result to its exact native turn and usage. Check whether new and stale lock owners are distinguished and that an ambiguous launch or lock outcome stays visible.
- If no path passes, document the precise blocker, any verified supported control, the smallest candidate change, and the missing proof. Keep the lightweight native Codex comparator separate from AIPR review authority.

Deliver a sanitized provider/host matrix and evidence-backed recommendation for #426. This spike does not change #100.

## Results

[Research findings](attachments/codex-review-lock-results.md) · [Sanitized receipt](attachments/codex-review-lock-receipt.json) · [Independent evidence review](attachments/independent-evidence-review.md).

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

