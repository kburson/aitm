---
{
  "blocked-by": [],
  "blocking": [
    1240
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/agent-cost.md",
    "retro/checks.json",
    "retro/qualification.md",
    "retro/trunk-jobs.json",
    "retro/verified.json"
  ],
  "id": 1239,
  "issue": "https://github.com/kburson/aitm/issues/1239",
  "kind": "story",
  "origin": ".aitm/stories/002/264/plan/viewer-pickup.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Supply the private dependency-map export required by the local viewer",
  "trips": []
}
---

# [Core] Supply the private dependency-map export required by the local viewer

[Issue](https://github.com/kburson/aitm/issues/1239)

Follow-up to #264 · Parent #1 · P3 · Rank 330 · M · Preliminary 3.75 implementation agent-hours. #72 and #250 are delivered. Refine with the Core export owner before coding.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)

## Acceptance

- [x] Agree and review a versioned private Core export contract with the viewer owner. Preserve existing consumers. Bind repository, source commit and tree, lifecycle provenance and cutoff, permitted identities, titles, fields and visibility profile digest.
- [x] Provide admitted containment, authoritative direct blockers, independent reverse hints, directional coverage and safe unresolved-record information. Withhold unavailable data without leaking excluded identities, counts, links or diagnostics.
- [x] Reproduce the two-story case in the pickup findings. Removing a reverse hint must leave the declared edge intact. Distinguish incomplete zero known links from verified empty. Check missing required data, profile mismatch, hidden intermediates and stale source identity.
- [x] Qualify a private installed artifact and matching schema against the shared D2 cases. Record version, digest, compatibility and evidence for the viewer. No hosting or public release.

Delivered by [PR #1371](https://github.com/kburson/aitm/pull/1371) at e7423ac8712555a33785e199267167f8e95bad4e. [Private qualification and Viewer handoff](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1239/retro/qualification.md). Actual 0.4953 hours is partial and includes waits. #1240 remains separate.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex and branch reviewer | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · Contract | 8,832 | 13,785 | 6,122 | 0.02336412 | Unknown |
| Grok 4.7 · Revision | 8,832 | 12,242 | 2,844 | 0.01562776 | Unknown |
| Grok 4.7 · SAR and XPR | 8,832 | 20,789 | 15,052 | 0.04634404 | Unknown |

Reported review usage only. Unattributed usage and billed totals remain unknown.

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

