---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-268.json",
    "plan/2026-11-12-268-pilot-findings.md",
    "plan/closure-receipt.json",
    "plan/macos-pilot-readback.json",
    "plan/macos-pilot-receipt.json",
    "plan/reviews/268-independent-review.md"
  ],
  "id": 268,
  "issue": "https://github.com/kburson/aitm/issues/268",
  "kind": "story",
  "origin": ".aitm/stories/001/146/plan/2026-11-12-146-trusted-observation-replan.md",
  "parent": 146,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#146 Spike] Qualify a synthetic macOS/APFS observation boundary",
  "trips": []
}
---

# [#146 Spike] Qualify a synthetic macOS/APFS observation boundary

[Issue](https://github.com/kburson/aitm/issues/268)

Parent #146. Rank 50. Timebox 3.5 implementation agent-hours. Owner authorized one same-repository macos-26 job on a disposable branch with an allowlisted synthetic fixture.

Verify APFS on the test volume, distinct controller and unprivileged worker identities, and protected receipt custody before running the fixture. Verify an external catalog and outcome checks, both full and selected assignments, and explicit refusal when evidence is missing or untrusted. Publish the exact run evidence and obtain independent review. The fixture scope and limits are part of the result.

The existing #103 gate remains in effect. #146 remains open pending its own qualification disposition. #148 and #267 remain on hold.

[Reviewed #146 plan](https://github.com/kburson/aitm/blob/10992dc57915f84adafcb5ffb90f1ab04c70c856/.aitm/stories/001/146/plan/2026-11-12-146-trusted-observation-replan.md)

## Hosted evidence

One synthetic macOS/APFS job ran seven fixture invocations. [Controller receipt](plan/macos-pilot-receipt.json) · [GitHub readback](plan/macos-pilot-readback.json).

## Reviewed disposition

[Findings](plan/2026-11-12-268-pilot-findings.md) · [Independent review](plan/reviews/268-independent-review.md). The result is bounded to the synthetic fixture.

## Closure

The synthetic spike evidence was independently accepted. [Closure receipt](plan/closure-receipt.json).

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

