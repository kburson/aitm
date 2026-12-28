---
{
  "blocked-by": [
    118,
    199,
    201,
    202,
    203,
    209,
    210,
    300,
    303,
    310
  ],
  "blocking": [
    120,
    122,
    296,
    330
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-delivery-source-recovery-1-119.json",
    "attachments/timing/full-auto-destination-develop-1-119.json",
    "attachments/timing/full-auto-m09-measured-119.json",
    "plan/2026-11-13-119-qualified-sources-reacceptance-r2.md",
    "plan/2026-11-13-119-qualified-sources-reacceptance-r3.md",
    "plan/2026-11-13-119-qualified-sources-reacceptance.md",
    "plan/2026-11-15-119-destination-delivery-jit.md",
    "plan/2026-11-15-119-destination-only-post-split-refine.md",
    "plan/2026-11-15-119-destination-writes-refine.md",
    "plan/2026-11-15-119-destination-writes-split.md",
    "plan/delivery-independent-source-r1-receipt.json",
    "plan/delivery-independent-source-r1.md",
    "plan/delivery-independent-source-r2-receipt.json",
    "plan/delivery-independent-source-r2.md",
    "plan/delivery-local-test-pre-319.json",
    "plan/delivery-local-test.json",
    "plan/delivery-measured-actual.json",
    "plan/delivery-narrow-develop-actual-board.json",
    "plan/delivery-native-close.json",
    "plan/delivery-recovery-local-test.json",
    "plan/delivery-signed-hosted-r1.json",
    "plan/delivery-signed-hosted-r2.json",
    "plan/delivery-source-recovery-actual.json",
    "plan/delivery-source-recovery-tests.json",
    "plan/delivery-verified-delivery.json",
    "plan/destination-delivery-independent-jit-receipt.json",
    "plan/destination-delivery-independent-jit.md",
    "plan/destination-only-independent-refine-receipt.json",
    "plan/destination-only-independent-refine.md",
    "plan/destination-only-project-planning.json",
    "plan/destination-writes-independent-refine-receipt.json",
    "plan/destination-writes-independent-refine.md",
    "plan/destination-writes-independent-split-receipt.json",
    "plan/destination-writes-independent-split.md",
    "plan/jit-accepted-conditions.md",
    "plan/jit-baseline-skipped-revision.txt",
    "plan/jit-baseline-version-audit.txt",
    "plan/narrow-develop-board.json",
    "plan/project-delivery-review-r1.json",
    "plan/project-delivery-review-r2.json",
    "plan/project-delivery-source-recovery-actual.json",
    "plan/project-delivery-test.json",
    "plan/project-m09-partial-actual.json",
    "plan/qualified-source-graph-readback.json",
    "plan/qualified-source-review-r1.md",
    "plan/qualified-source-review-r2.md",
    "plan/qualified-source-review-r3.md",
    "plan/qualified-source-review-status.json",
    "plan/reviews/archived-review-token-counts.json"
  ],
  "id": 119,
  "issue": "https://github.com/kburson/aitm/issues/119",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M09] Project writes and ACK",
  "trips": []
}
---

# [M09] Project writes and ACK

[Issue](https://github.com/kburson/aitm/issues/119)

[GitHub issue #119](https://github.com/kburson/aitm/issues/119) · [Parent #100](../100/story.md) · [Accepted plan leaf M09](../100/plan/multi-project-usage-monitor-implementation-plan.md#m09-guarded-destination-writes-and-ack)

**Required predecessors** [M08 #118](../118/story.md).

Apply the accepted plan’s [legacy command surface after adoption](https://github.com/kburson/aitm/blob/be326aa06bbf0180969ecadb8df74cf4a37a62c4/.aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md#legacy-command-surface-after-adoption).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M09. Guarded destination writes and ACK

**Files** Create `S/monitor_writer.py` and `T/test_monitor_delivery.py`. Extend `S/monitor_journal.py` and `S/ledger.py`.

**Contract** `ProjectDelivery.commit(claim: PendingClaim) -> ProjectWriteReceipt` and `RoutingJournal.ack(receipt: ProjectWriteReceipt) -> PublicationCandidate`. Reuse stable project pseudonyms and guarded transactions. `ProjectDelivery.attach(ledger: Ledger) -> WriterCustody` retains the original guard through coordinator attachment. M16 recognizes a late legacy revision only by verifying native lineage against the existing row with the adopted #83 project key and request-key algorithm. Bind the matching service claim to that original project. A project pseudonym alone cannot seed a service claim. Both operations compare exact lineage and revisions. Bound pending capacity per destination. A failed destination keeps pending state and backpressure for its shared stream. Reserve progress capacity for independent healthy streams. `RoutingJournal.publication_candidate(change: JournalChange) -> PublicationCandidate` creates a view change for a verified journal-only dispute or coverage event without inventing a project write ACK. A folded parent replaces eligible published children only after its actual write ACK and then in one publication candidate.

- [ ] Write `test_restart_at_reserve_commit_and_ack_yields_one_row`, `test_stale_ack_never_rewinds_publication`, and `test_full_destination_queue_preserves_independent_progress`. Add `test_late_conflict_after_ack_produces_dispute_without_new_write` and `test_folded_replacement_and_child_withdrawal_share_view`. Assert a blocked stream’s cursor remains replayable and settlement after recovery preserves two distinct project scopes.
- [ ] Run red. Implement guarded delivery and bounded dispositions. Run green with `test_monitor_journal.py` and `test_ledger.py`. Commit M09.

The [reviewed M08 split](../118/plan/2026-11-10-118-m08b-revision-disposition-split.md) requires [M08a #118](../118/story.md) and [M08b #199](../199/story.md).

The [second independently reviewed M08b split](../199/plan/2026-11-10-199-m08b-proof-split.md) retains #118 and #199 and adds direct prerequisites [#201](../201/story.md), [#202](../202/story.md), [#203](../203/story.md), [#204](../204/story.md). Keep the project write ACK and atomic publication of a qualifying folded replacement in M09. [Native split receipt](../199/plan/2026-11-10-199-m08b-proof-split-receipt.json).

The [accepted M08b4 split](../203/plan/2026-11-10-203-disposition-proof-split.md) adds direct [#209](../209/story.md) and [#210](../210/story.md) prerequisites while keeping all prior journal gates.

## Qualified-source release re-acceptance

The [exact R3 amendment](plan/2026-11-13-119-qualified-sources-reacceptance-r3.md) passed [independent re-acceptance](plan/qualified-source-review-r3.md). [Review status and exact digests](plan/qualified-source-review-status.json). [M08b6 #295](../../002/295/story.md) was verified as the direct replacement before removing #204’s edge. [M09-Folded #296](../../002/296/story.md) depends on #119 and #204. #119 enters Refine after verified delivery of #295. The amended M09 section of R3 supersedes the frozen excerpt above. [Native graph readback](plan/qualified-source-graph-readback.json).

## Current qualified-cost prerequisite

[#300](https://github.com/kburson/aitm/issues/300) is the verified direct first-release prerequisite. Its scope is the source exclusion and sanitized coverage proof. All remaining downstream delivery gates apply.

## Refine and split re-acceptance

Refine identified new durable state for destination receipts and ACK. Independent re-acceptance approved a separate journal-only candidate story in Epic #100. #119 remains in Refine until that verified replacement prerequisite closes. [Refine](plan/destination-writes-independent-refine.md) · [Accepted split](plan/2026-11-15-119-destination-writes-split.md) · [Independent acceptance](plan/destination-writes-independent-split.md).

[#310](https://github.com/kburson/aitm/issues/310) is the verified M09a prerequisite. #119 retains guarded destination custody, ACK and bounded queues. [Native readback](../../003/310/plan/native-split-readback.json).

## Narrowed independent Refine

The narrowed destination and ACK slice passed Refine after #310 closed. The board estimate is 3.6 hours, Size M. JIT owns exact custody, schema, lineage, retry and queue behavior. [Scope](plan/2026-11-15-119-destination-only-post-split-refine.md) · [Refine receipt](plan/destination-only-independent-refine-receipt.json).

## Destination delivery JIT

The exact destination delivery plan passed independent JIT. The accepted conditions bind the versioned guards and initial red tests. [Plan](plan/2026-11-15-119-destination-delivery-jit.md) · [Conditions](plan/jit-accepted-conditions.md) · [Receipt](plan/destination-delivery-independent-jit-receipt.json).

## Local Test

Exact locked delivery, restart, ACK, queue and legacy compatibility checks passed. [Evidence](plan/delivery-local-test.json).

## Independent source

The exact destination custody and ACK candidate passed signed Test. Independent source returned **HOLD**. [Signed Test](plan/delivery-signed-hosted-r1.json) · [Source receipt](plan/delivery-independent-source-r1-receipt.json).

## Source review recovery

The first source review accepted the implementation and held on test evidence. [Test-only recovery](plan/delivery-source-recovery-tests.json) covers each blocking case. The candidate entered Test before the ordinary recovery review.

## Independent source recovery

The test-only correction passed exact locked and signed hosted Test. Independent source recovery returned **PASS**. [Signed Test](plan/delivery-signed-hosted-r2.json) · [Source receipt](plan/delivery-independent-source-r2-receipt.json).

## Close

PR #318 merged to trunk after signed hosted Test and independent source review. Native state is Closed Completed and the Project is Done. [Delivery](plan/delivery-verified-delivery.json) · [Native Close](plan/delivery-native-close.json).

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

