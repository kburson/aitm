---
{
  "blocked-by": [
    119
  ],
  "blocking": [
    123,
    126
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-recovery-fence-develop-1-122.json",
    "attachments/timing/full-auto-recovery-fence-refine-1-122.json",
    "plan/2026-11-15-122-recovery-publication-fence-jit-r2.md",
    "plan/2026-11-15-122-recovery-publication-fence-jit.md",
    "plan/2026-11-15-122-recovery-publication-fence-refine-r2.md",
    "plan/2026-11-15-122-recovery-publication-fence-refine.md",
    "plan/jit-entry-proof.txt",
    "plan/jit-r2-exact-proof.txt",
    "plan/measured-actual.json",
    "plan/planning-board.json",
    "plan/producer-test-board.json",
    "plan/recovery-fence-exact-base-helpers.txt",
    "plan/recovery-fence-independent-jit-r1-receipt.json",
    "plan/recovery-fence-independent-jit-r1.md",
    "plan/recovery-fence-independent-jit-r2-receipt.json",
    "plan/recovery-fence-independent-jit-r2.md",
    "plan/recovery-fence-independent-refine-r1-receipt.json",
    "plan/recovery-fence-independent-refine-r1.md",
    "plan/recovery-fence-independent-refine-r2-receipt.json",
    "plan/recovery-fence-independent-refine-r2.md",
    "plan/recovery-fence-independent-source-r1-receipt.json",
    "plan/recovery-fence-independent-source-r1.md",
    "plan/recovery-fence-independent-source-r2-receipt.json",
    "plan/recovery-fence-independent-source-r2.md",
    "plan/recovery-fence-local-test.json",
    "plan/recovery-fence-native-close.json",
    "plan/recovery-fence-project-dev.json",
    "plan/recovery-fence-project-refine.json",
    "plan/recovery-fence-project-source-r1.json",
    "plan/recovery-fence-project-source-r2.json",
    "plan/recovery-fence-signed-hosted-r1.json",
    "plan/recovery-fence-signed-hosted-r2.json",
    "plan/recovery-fence-source-recovery-local-test.json",
    "plan/recovery-fence-verified-delivery.json",
    "plan/refine-r2-board.json",
    "plan/reviews/archived-review-token-counts.json",
    "plan/witness-before-receiver-checkpoint.json"
  ],
  "id": 122,
  "issue": "https://github.com/kburson/aitm/issues/122",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M12] Recovery and publication fence",
  "trips": []
}
---

# [M12] Recovery and publication fence

[Issue](https://github.com/kburson/aitm/issues/122)

[GitHub issue #122](https://github.com/kburson/aitm/issues/122) · [Parent #100](../100/story.md) · [Accepted plan leaf M12](../100/plan/multi-project-usage-monitor-implementation-plan.md#m12-independent-recovery-and-publication-fence)

**Required predecessors** [M09 #119](../119/story.md).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M12. Independent recovery and publication fence

**Files** Create `S/monitor_recovery.py` and `T/test_monitor_recovery_fence.py`.

**Contract** `RecoveryFence.protect(candidate: PublicationCandidate) -> FencedPublication` and `RecoveryFence.record_export_intent(delivery: ReceiverDelivery) -> ExportIntent`. Durably append the monotonic tail and authenticated decision digests before exposing a report view or sending an export. Keep the tail outside rollback snapshots. Prepared but interrupted publication can block replay without asserting it was exposed. Add `RecoveryFence.record_receiver_evidence(intent: ExportIntent, evidence: VerifiedReceiverEvidence) -> ReceiverDisposition`. Bind the intent and independently verified receipt or absence to the receiver identity, immutable key and payload digest. Record accepted or retry-eligible outcomes durably. Unknown or conflicting evidence remains held. A retry after verified absence must use the same receiver, key and bytes.

- [ ] Write `test_view_cannot_escape_before_recovery_fsync`, `test_restore_with_only_old_witness_holds_replay`, and `test_interrupted_export_requires_receiver_reconciliation`. Inject failure before and after persistence. Assert replay stops at the last proven common boundary when the current witness is missing.
- [ ] Run red. Implement durable write-ahead witness and recovery verification. Run green with `test_monitor_journal.py` and `test_monitor_delivery.py`. Commit M12.

## Refine

Verified #119 Close releases this leaf at Rank 260. [Refine packet](plan/2026-11-15-122-recovery-publication-fence-refine.md) carries the accepted coverage-only amendment.

[Initial Refine](plan/recovery-fence-independent-refine-r1-receipt.json) held on candidate authority. [The recovery packet](plan/2026-11-15-122-recovery-publication-fence-refine-r2.md) binds the existing candidate and exact closed #310 to #119 chain.

Independent Refine recovery passed at 3.8 hours, Size M. The exact delivered coverage control and candidate custody enter [JIT](plan/2026-11-15-122-recovery-publication-fence-jit.md). [Refine receipt](plan/recovery-fence-independent-refine-r2-receipt.json).

## Develop

Independent JIT recovery passed. The two allowed paths and 2.4-hour witness checkpoint are bound to the [exact plan](plan/2026-11-15-122-recovery-publication-fence-jit-r2.md) and [JIT receipt](plan/recovery-fence-independent-jit-r2-receipt.json).

## Test

The witness passed the checkpoint before receiver work. The exact candidate passed 1,366 locked local tests. [Test proof](plan/recovery-fence-local-test.json) · [PR #321](https://github.com/kburson/aitm/pull/321).

## Independent source

The exact recovery and receiver fence passed signed Test. Independent source returned **HOLD**. [Signed Test](plan/recovery-fence-signed-hosted-r1.json) · [Source receipt](plan/recovery-fence-independent-source-r1-receipt.json).

## Source recovery

The first source review held on the physical rollback root and current-base helper proof. The candidate pins the derived journal store and revalidates its custody. [Exact-base proof](plan/recovery-fence-exact-base-helpers.txt).

## Independent source recovery

The exact recovery and receiver fence passed signed Test. Independent source returned **PASS**. [Signed Test](plan/recovery-fence-signed-hosted-r2.json) · [Source receipt](plan/recovery-fence-independent-source-r2-receipt.json).

## Close

PR #321 merged to trunk after signed hosted Test and independent source review. Native state is Closed Completed and the Project is Done. [Delivery](plan/recovery-fence-verified-delivery.json) · [Native Close](plan/recovery-fence-native-close.json).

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
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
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

