---
{
  "blocked-by": [],
  "blocking": [
    1245,
    1246,
    1247
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/reviews/grok-0c4f35fe7.md",
    "plan/reviews/grok-adc952b28.md",
    "plan/reviews/grok-bdd96b41f.md",
    "plan/reviews/grok-c08704705.md",
    "plan/reviews/source.md",
    "retro/agent-cost.md",
    "retro/delivery.md",
    "retro/pr-checks.json",
    "retro/qualification.json",
    "retro/verified-pr.json"
  ],
  "id": 1244,
  "issue": "https://github.com/kburson/aitm/issues/1244",
  "kind": "story",
  "origin": ".aitm/stories/012/1243/story.md",
  "parent": 1243,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Adoption] Install and qualify a reversible private AITM build",
  "trips": []
}
---

# [Adoption] Install and qualify a reversible private AITM build

[Issue](https://github.com/kburson/aitm/issues/1244)

Parent #1243 · P1 · Rank 10 · S · Preliminary 3 implementation agent-hours. Prioritize before the next delivery wave.

Establish the exact Core, GitHub provider and supporting tools used by AITM without disrupting Usage data or existing sessions.

## Acceptance criteria

- [x] Record source commit, wheel hashes, interpreter and prior launchers. Stage a side-by-side private environment.
- [x] Prove discovery and placement of all fourteen IDs, clean CLI startup and unchanged Usage data. Exercise failed installation and restoration.
- [x] Supply a repeatable rebuild and requalification command for the final candidate. No live cutover.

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

