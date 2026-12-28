---
{
  "blocked-by": [
    1245,
    1246,
    1247
  ],
  "blocking": [
    1249
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/reviews/grok-18e1c631b.md",
    "plan/reviews/grok-d8d5e67e8.md",
    "plan/reviews/source.md",
    "retro/agent-cost.md",
    "retro/delivery.md",
    "retro/isolated-apply.json",
    "retro/isolated-replay.json",
    "retro/pr-checks.json",
    "retro/qualification.json",
    "retro/selector.jsonl",
    "retro/verified-pr.json"
  ],
  "id": 1248,
  "issue": "https://github.com/kburson/aitm/issues/1248",
  "kind": "story",
  "origin": ".aitm/stories/012/1243/story.md",
  "parent": 1243,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Adoption] Commit default and user TOML and gate native Done on all 14 guards",
  "trips": []
}
---

# [Adoption] Commit default and user TOML and gate native Done on all 14 guards

[Issue](https://github.com/kburson/aitm/issues/1248)

Parent #1243 · P1 · Rank 50 · L · Preliminary 8 implementation agent-hours. Prioritize before the next delivery wave.

Make AITM’s configuration a reusable example with deterministic committed overrides.

Blocked by #1245, #1246, #1247.

## Acceptance criteria

- [x] Commit both root files. Select aitm.user.toml before aitm.default.toml by presence, with no layering. Fail closed on invalid selection and preserve legacy installations.
- [x] Use the same pinned resolver for setup, migration, verification, policy changes, recovery and replay. Validate all fourteen checks in both AITM profiles.
- [x] Wire pre-close evidence and signoff, preserve native relationships without auto-close, and verify publication plus audit. Rehearse with live cutover disabled.
- [x] Treat aitm.user.toml as a full replacement for aitm.default.toml. Reject an invalid override. Ignore uncommitted edits. Test adding and removing the override, including legacy proof replay.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)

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

