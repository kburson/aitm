---
{
  "blocked-by": [],
  "blocking": [
    2,
    100
  ],
  "children": [
    457,
    458,
    459,
    461
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/2026-11-26-delivery-sign-off.md"
  ],
  "id": 456,
  "issue": "https://github.com/kburson/aitm/issues/456",
  "kind": "epic",
  "origin": ".aitm/stories/004/455/attachments/455-findings.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Session-owned agent activity and cost reporting",
  "trips": []
}
---

# [Epic] Session-owned agent activity and cost reporting

[Issue](https://github.com/kburson/aitm/issues/456)

[GitHub #456](https://github.com/kburson/aitm/issues/456)

Implement the delivery recommendation approved after [Spike #455](https://github.com/kburson/aitm/issues/455). The agent in a live chat owns recording its own turns and the turns it supervises. Publish sanitized, attributable evidence to each story on `planning`.

## Delivery

1. Capture and publish exact per-turn receipts from explicitly supervised sessions.
2. Build pinned story effort and cost reports with visible coverage and pricing provenance.
3. Provide a deterministic planning producer for the Core Cost receiver fixture. Live receiver qualification stays in #230 and retains #51.

Use the shipped #435 portable assets and the narrow validated #100 components. Native provider scope follows advertised, verified routes. The epic excludes always-on global discovery, host-service adoption and rollback. [Research findings](https://github.com/kburson/aitm/blob/f39eb4d681c86f3c9a747d606e95d969e900b43b/.aitm/stories/004/455/attachments/455-findings.md) · [Child assessment](https://github.com/kburson/aitm/blob/f39eb4d681c86f3c9a747d606e95d969e900b43b/.aitm/stories/004/455/attachments/100-child-assessment.md)

## Kickoff

First delivery story [#457](../457/story.md) has started design. Its story holds the engagement and cost records.

[Spike #461](https://github.com/kburson/aitm/issues/461) validates agent-owned settlement and publication at story closeout after #457.

## Aggregate delivery

All four children delivered the approved scope. The epic qualification passed 54 focused tests on the delivered trunk. [Acceptance mapping, sign-off, and Agent Cost](retro/2026-11-26-delivery-sign-off.md).

GitHub issue closed at `2026-11-26T14:33:12Z`. Project 24 read back **Done** with [closeout PR #465](https://github.com/kburson/aitm/pull/465) linked.

## Core producer prerequisite

The completed #456 delivery directly satisfies the Core #2 producer prerequisite. The former gate through #100 was retired when #100 closed as superseded. #230 retains live receiver qualification.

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

