---
{
  "blocked-by": [
    1239
  ],
  "blocking": [
    1241
  ],
  "children": [
    1372,
    1373,
    1374,
    1375
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/agent-cost.md",
    "retro/checks.json",
    "retro/qualification.md",
    "retro/trunk-jobs.json",
    "retro/verified.json"
  ],
  "id": 1240,
  "issue": "https://github.com/kburson/aitm/issues/1240",
  "kind": "epic",
  "origin": ".aitm/stories/002/264/plan/viewer-pickup.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Viewer] Deliver interactive dependency maps in the private local viewer",
  "trips": []
}
---

# [Viewer] Deliver interactive dependency maps in the private local viewer

[Issue](https://github.com/kburson/aitm/issues/1240)

Owner-approved transfer of D5–D7 from #264. Parent #1 · P3 · Rank 340 · Epic · Preliminary 14 implementation agent-hours. Blocked by #1239. Independent of #258 and #1171.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)

## Acceptance and sequence

- [x] D5 (3.75 h). Pin the approved private Core export and verify the admission contract before UI work. Implement the TypeScript projection through the #250 adapter. Run all shared D2 fixtures, including restricted visibility, directional gaps, cycle holds, gates, reverse disagreements and shortest witnesses. Register Python and TypeScript parity in CI.
- [x] D6a (2.75 h). Implement exploration, selection, filtering and collapse. Preserve shared and focused nodes. Restore declarations when visible witnesses disappear.
- [x] D6b (3.75 h). Integrate a top-to-bottom graph, keyboard and pointer navigation, equivalent accessible text, detail and nested links into #251. Verify focus recovery, audit paths, withheld readiness and narrow layout.
- [x] D7 (3.75 h). Commit only the latest eligible refresh atomically. Clear every old surface on project or audience change. Test stale and revoked inputs, state-only changes and selection recovery. Qualify the full viewer build, tests, clean private installation, pinned replay and read-only behavior.

Use the linked plan for the full test matrix. Decompose at pickup. Record exact CI, independent review, receipts and signoff. No hosted deployment required.

Delivered by [PR #1376](https://github.com/kburson/aitm/pull/1376) at 655bf31208b8a0a49a3d322c9f0647dc35345724. [Private qualification and signoff](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1240/retro/qualification.md). Partial Actual 0.513 hours includes waits.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · f3bb7477f | 1,152 | 38,970 | 14,128 | 0.05551656 | Unknown |
| Grok 4.7 · cb97d8e75 | 1,280 | 40,027 | 18,934 | 0.06606132 | Unknown |

Review usage applies to the whole change. Child allocations and billed totals are unknown.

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

