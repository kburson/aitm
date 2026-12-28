---
{
  "blocked-by": [
    377
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/reviews/2026-11-18-373-physical-custody-source-review.md",
    "plan/trusted-pr-380.json",
    "retro/2026-11-18-373-delivery.md"
  ],
  "id": 373,
  "issue": "https://github.com/kburson/aitm/issues/373",
  "kind": "story",
  "origin": ".aitm/stories/003/370/plan/2026-11-18-370-linux-suite-then-tia-probe.md",
  "parent": 372,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Prove private ledger custody without APFS",
  "trips": []
}
---

# Prove private ledger custody without APFS

[Issue](https://github.com/kburson/aitm/issues/373)

[GitHub issue #373](https://github.com/kburson/aitm/issues/373) · [Parent #372](../372/story.md) · [Plan](../370/plan/2026-11-18-370-linux-suite-then-tia-probe.md)

Project 24 Rank 500. Priority P2. Size S. Estimate 3 agent-hours.

#377 has moved the required Python jobs to Linux and taken the Mac-only tests off the required path. This pull request runs on that suite.

The writer guard and the project directory stay distinct physical directories. Identity is `(st_dev, st_ino)` from `ledger._path_id`. Two spellings of one inode are one directory. The proof is a same-inode fixture. A `/System/Volumes/Data` path is not part of the proof.

Cover `ledger._guard_path` and `backup._require_outside`.

This story does not change `.github/workflows/ci.yml`, `tools/ci/tia/local.py`, or the #355 advisory command.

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

