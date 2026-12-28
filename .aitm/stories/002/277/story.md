---
{
  "blocked-by": [],
  "blocking": [
    278,
    289
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-277.json",
    "plan/2026-11-13-277-canonical-ci-intake-plan.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/historical-rerun.json",
    "plan/hosted-attempt-1.json",
    "plan/hosted-attempt-2.json",
    "plan/hosted-attempt-3.json",
    "plan/hosted-signature.json",
    "plan/live-current.json",
    "plan/premerge-rules.json",
    "plan/premerge-verifier.json",
    "plan/reviews/formal-review.md",
    "plan/reviews/plan-review.md",
    "plan/reviews/source-assessment.md",
    "plan/shadow.json",
    "plan/tree-disposition.json",
    "plan/trusted-verifier.json",
    "retro/2026-11-13-277-implementer-retrospective.md"
  ],
  "id": 277,
  "issue": "https://github.com/kburson/aitm/issues/277",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Verify canonical full-CI evidence for advisory warnings",
  "trips": []
}
---

# [#133] Verify canonical full-CI evidence for advisory warnings

[Issue](https://github.com/kburson/aitm/issues/277)

<!-- aitm-133-advisory-canonical-intake -->

Parent #133. Rank 70. No implementation predecessor.

Read canonical #103 full trunk push metadata and exact attempt jobs. Pin the repository, workflow, target, current SHA and latest attempt. Retain failure with missing sibling evidence. Validate green against complete #103 evidence. Exercise failure without artifact, stale delivery and unavailable evidence in shadow. Deliver read-only replayable decisions. Existing #103 remains the gate.

[Reviewed replacement scope](https://github.com/kburson/aitm/blob/7d5e0d332ef328c48c4e3428089cb33253c65a8e/.aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md).

## Reviewed plan

[Implementation plan](plan/2026-11-13-277-canonical-ci-intake-plan.md) · [Independent review](plan/reviews/plan-review.md).

## Test evidence

[Live green](plan/live-current.json) · [Shadow decisions](plan/shadow.json) · [Replay recipe](plan/shadow.py) · [Local tests](plan/local-test.log) · [PR #281](https://github.com/kburson/aitm/pull/281).

## Replacement candidate

The source review found a readback path that dropped authenticated red evidence and a timestamp rule that rejected valid reruns. The replacement retains red with a freshness gap, distinguishes malformed sibling evidence, and accepts provider rerun record timestamps. The exact candidate passed 158 local tests and repeated [live and shadow validation](plan/offline-replay.log).

## Hosted base timeouts

The exact candidate's Python, quality and file checks passed on attempts 1 and 2. The inherited serial base lane reached its configured eight-minute job limit before artifact upload on both attempts. [Attempt 1](https://github.com/kburson/aitm/actions/runs/43409093456/attempts/1) · [Attempt 2](https://github.com/kburson/aitm/actions/runs/43409093456/attempts/2).

## Independent source assessment

[Exact candidate source and advisory evidence assessment](plan/reviews/source-assessment.md) found no material issues. Formal review admission depends on complete hosted #103 evidence. [Hosted attempt 3](https://github.com/kburson/aitm/actions/runs/43409093456/attempts/3) retained the same base timeout.

## Exact candidate and review

[Trusted #103 verifier](plan/trusted-verifier.json) · [Signed review](plan/reviews/formal-review.md).

## Delivery

[Verified exact-tree delivery](plan/delivery.json) · [Pre-merge #103 verifier](plan/premerge-verifier.json).

## Closure

[Verified closure receipt](plan/closure-receipt.json).

## Implementer sign-off

[Signed retrospective](retro/2026-11-13-277-implementer-retrospective.md).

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

