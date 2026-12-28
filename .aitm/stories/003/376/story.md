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
    "plan/2026-11-19-376-portable-launcher.md",
    "plan/reviews/2026-11-19-376-portable-launcher-source-review.md",
    "plan/trusted-pr-382.json",
    "retro/2026-11-19-376-delivery.md"
  ],
  "id": 376,
  "issue": "https://github.com/kburson/aitm/issues/376",
  "kind": "story",
  "origin": ".aitm/stories/003/370/plan/2026-11-18-370-linux-suite-then-tia-probe.md",
  "parent": 372,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Run product tests on the Linux runner",
  "trips": []
}
---

# Run product tests on the Linux runner

[Issue](https://github.com/kburson/aitm/issues/376)

[GitHub issue #376](https://github.com/kburson/aitm/issues/376) · [Parent #372](../372/story.md) · [Plan](../370/plan/2026-11-18-370-linux-suite-then-tia-probe.md)

Project 24 Rank 530. Priority P2. Size S. Estimate 3 agent-hours.

#377 has moved `python-base` and `python` to `ubuntu-24.04` and stopped the Darwin APFS pass/fail in the workflow, `python_gate.py`, and `verify_pr.py`. This story finishes the launcher and the suite policy on that Linux run.

`tools/ci/tia/baseline.py` records the Linux run. It records the Ubuntu image, `Linux`, and the filesystem the host reports. `tools/ci/tia/suites.json` uses one portable runner. Its capabilities are private mode bits, `O_NOFOLLOW`, and exclusive rename. `tools/ci/tia/local.py` stops requiring Darwin, APFS, and native ACL. Git is resolved from `PATH` in `local.py` and `tools/ci/tia/snapshot.py`. `tools/ci/policy.json` drops the firmlink skip.

Start the `local.py` edit after [pull request #369](https://github.com/kburson/aitm/pull/369) merges. #355 keeps the accepted advisory command. That sequence is a note. #355 is not a blocker.

`.github/workflows/ci.yml` stays as #377 left it.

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

