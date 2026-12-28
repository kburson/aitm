---
{
  "blocked-by": [
    203
  ],
  "blocking": [
    119,
    210
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/capture-final-hold-actual-readback-input.json",
    "attachments/timing/capture-fix-actual-readback-input.json",
    "attachments/timing/capture-isolation-actual-readback-input.json",
    "attachments/timing/develop-actual-readback-input.json",
    "attachments/timing/full-auto-capture-final-hold-1-209.json",
    "attachments/timing/full-auto-capture-isolation-checkpoint-1-209.json",
    "attachments/timing/full-auto-develop-1-209.json",
    "attachments/timing/full-auto-hosted-retry-6-209.json",
    "attachments/timing/full-auto-jit-1-209.json",
    "attachments/timing/full-auto-refine-1-209.json",
    "attachments/timing/full-auto-retest-1-209.json",
    "attachments/timing/full-auto-rework-1-209.json",
    "attachments/timing/full-auto-test-1-209.json",
    "attachments/timing/full-auto-trunk-refresh-1-209.json",
    "attachments/timing/hosted-retry-6-actual-readback-input.json",
    "attachments/timing/jit-actual-readback-input.json",
    "attachments/timing/refine-actual-readback-input.json",
    "attachments/timing/retest-actual-readback-input.json",
    "attachments/timing/rework-actual-readback-input.json",
    "attachments/timing/test-actual-readback-input.json",
    "plan/2026-11-11-209-jit-review.md",
    "plan/2026-11-11-209-journal-disposition-jit.md",
    "plan/2026-11-11-209-journal-disposition-refine-held-r1.md",
    "plan/2026-11-11-209-journal-disposition-refine.md",
    "plan/2026-11-11-209-refine-review-r1.md",
    "plan/2026-11-11-209-refine-review-r2.md",
    "plan/close-dependency-readback.json",
    "plan/corrected-hosted-baseline-id-reconciliation.json",
    "plan/corrected-hosted-ci-receipt.json",
    "plan/corrected-hosted-failed-a1.json",
    "plan/corrected-hosted-failed-a2.json",
    "plan/corrected-hosted-failed-a3.json",
    "plan/corrected-local-test-inventory.json",
    "plan/current-signed-gate-hold.json",
    "plan/delivery-checklist.md",
    "plan/develop-native-graph.json",
    "plan/first-fresh-hosted-terminal.json",
    "plan/first-fresh-runner-annotations.json",
    "plan/fresh-exact-candidate-retry.json",
    "plan/fresh-exact-candidate.json",
    "plan/fresh-retry-local-test-inventory.json",
    "plan/hosted-baseline-id-reconciliation.json",
    "plan/hosted-capture-isolation-review.md",
    "plan/hosted-ci-receipt.json",
    "plan/isolated-hosted-a1-terminal.json",
    "plan/isolated-hosted-a2-terminal.json",
    "plan/isolated-hosted-a3-terminal.json",
    "plan/isolated-hosted-a4-terminal.json",
    "plan/isolated-hosted-a5-runner.json",
    "plan/isolated-hosted-a5-terminal.json",
    "plan/isolated-hosted-a6-run-identity.json",
    "plan/isolated-hosted-a6-terminal.json",
    "plan/isolated-hosted-a6-verifier-hold.json",
    "plan/isolated-local-test-inventory.json",
    "plan/legacy-reader-receipt.json",
    "plan/local-test-inventory.json",
    "plan/native-close-receipt.json",
    "plan/post-ci-source-review-held-r1.md",
    "plan/post-ci-source-review.md",
    "plan/premerge-native-graph.json",
    "plan/project-actual-refine.json",
    "plan/project-capture-isolation-readback.json",
    "plan/project-current-hosted-hold-readback.json",
    "plan/project-develop-readback.json",
    "plan/project-held-readback.json",
    "plan/project-hosted-retry-hold-readback.json",
    "plan/project-rereview-readback.json",
    "plan/project-retest-readback.json",
    "plan/project-review-readback.json",
    "plan/project-rework-readback.json",
    "plan/project-test-readback.json",
    "plan/refreshed-hosted-control-audit.md",
    "plan/refreshed-local-verification.md",
    "plan/refreshed-trunk-identity.json",
    "plan/second-fresh-hosted-terminal.json",
    "plan/second-fresh-runner-annotations.json",
    "plan/verified-delivery.json",
    "retro/2026-11-11-209-implementation-retrospective.md"
  ],
  "id": 209,
  "issue": "https://github.com/kburson/aitm/issues/209",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M08b4b] Atomic journal disposition and coverage projection",
  "trips": []
}
---

# [M08b4b] Atomic journal disposition and coverage projection

[Issue](https://github.com/kburson/aitm/issues/209)

[GitHub issue #209](https://github.com/kburson/aitm/issues/209) · [Epic #100](../100/story.md) · [Accepted split](../203/plan/2026-11-10-203-disposition-proof-split.md)

Direct child of Epic #100. Requires #203 and directly gates #119 and #210.

Record writer-verified disposition evidence in the private routing journal under independently reviewed v4 compatibility. Determine existing and late affected claims by their exact native half-open span. Write one atomic local JournalChange and retain historical views. Keep cursors, holds and disputes pending until M08b4c.

Exercise the #115 keyed Grok contradiction with the actual approved reader against existing durable claims. Record the missing Grok scope admission. Preserve unresolved quota-only, generic, mixed and aggregate diagnostics and copied-scope causal refusal. M09 owns publication and project ACK.

Project 24 Rank 228.1. Size and Estimate follow independent Refine and JIT. Start Date follows Develop.

## Independent Refine

[Round one](plan/2026-11-11-209-refine-review-r1.md) held on migration detail and misread the #119 dependency list. Both native reads included #202 and all eight dependencies. [Round two](plan/2026-11-11-209-refine-review-r2.md) passed the [amended Refine](plan/2026-11-11-209-journal-disposition-refine.md). Separate exact JIT is pending. [Measured Refine Actual](attachments/timing/refine-actual-readback-input.json) is a partial coordinator total from bounded progress intervals.

## Independent JIT acceptance

[Exact JIT](plan/2026-11-11-209-journal-disposition-jit.md), SHA-256 `ebf4dd8c2152e860a54b3dd3833715c07d69c198b58f9d545b8611392109128a`, passed [independent review](plan/2026-11-11-209-jit-review.md). The accepted implementation estimate is 3.90 agent-hours, Size M. The clean detached baseline passed 1,071 product and CLI tests and 182 helpers on literal trunk. Two earlier full attempts each had one inherited native capture setup refusal. Exact targeted repeats passed, and the final run used isolated fixture storage. The precise trigger was unverified.

The JIT's nonblocking notes guide implementation. A threatened four-hour cap, including recording still not green at 2.25 implementation agent-hours, requires an independent scope split before further Develop. The estimate covers implementation and focused verification, with delivery wait and review tracked separately. [Cumulative planning Actual evidence](attachments/timing/jit-actual-readback-input.json).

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

