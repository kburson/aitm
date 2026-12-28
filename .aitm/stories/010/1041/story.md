---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-12-05-current-child-format.md"
  ],
  "id": 1041,
  "issue": "https://github.com/kburson/aitm/issues/1041",
  "kind": "spike",
  "origin": ".aitm/stories/004/468/attachments/2026-12-05-idle-forwarded-publication.md",
  "parent": 468,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Characterize the current Desktop child rollout for #468",
  "trips": []
}
---

# [Spike] Characterize the current Desktop child rollout for #468

[Issue](https://github.com/kburson/aitm/issues/1041)

[GitHub #1041](https://github.com/kburson/aitm/issues/1041)

## Outcome

Determine the exact current Codex Desktop child rollout format and what the shipped #468-adjacent adapter needs to verify owner and child attribution.

## Acceptance

- Capture a genuine supervised Desktop child and exact owner dispatch. Compare the current child header with the parent's retained header and the supported adapter tuple.
- Identify native child start, parent and root correlation, terminal marker, counters, and any copied ancestor records. Reconcile native counters exactly.
- Run the shipped adapter against the exact scoped sources and record where it accepts or holds. Verify which wrong or ambiguous candidate shapes must remain pending.
- Record sanitized evidence and a derived fixture only when necessary to explain schema behavior. Keep native source logs and identifiers private.

Research child of #468. This spike records evidence before adapter implementation or rollout allowlist changes.

## Evidence

[Research findings](attachments/2026-12-05-current-child-format.md).


## Research closeout

The fresh child used the current retained format alongside a copied older owner header. One independent owner dispatch and one native request reconciled to 67,052 tokens. The research identified the mismatched-root and copied-ancestry holds implemented by #468.

The research is complete. [#468 delivery](../../004/468/retro/2026-12-05-468-delivery.md) used these results. [Linked implementation PR #1043](https://github.com/kburson/aitm/pull/1043)

### Agent Cost

| Measured scope | Cached input tokens | New input tokens | Output tokens |
| --- | ---: | ---: | ---: |
| One measured direct-child request | 66,176 | 863 | 13 |

The copied owner history and compatibility mirror did not add another child request. Overall Estimate, Actual, and billed cost are unknown. This table covers the stated witness and excludes unmeasured research and coordination.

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

