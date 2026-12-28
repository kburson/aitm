---
{
  "blocked-by": [
    117,
    182,
    194
  ],
  "blocking": [
    119,
    199
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-11-10-118-m08b-revision-disposition-split.md",
    "plan/2026-11-10-118-m08b-split-held-r1.md",
    "plan/2026-11-10-118-m08b-split-held-r2.md",
    "plan/2026-11-10-118-m08b-split-receipt.json",
    "plan/2026-11-10-118-pickup-review-r1.md",
    "plan/2026-11-10-118-pickup-review-r2.md",
    "plan/2026-11-10-118-pickup-review-r3.md",
    "plan/2026-11-10-118-routing-journal-held-r1.md",
    "plan/2026-11-10-118-routing-journal-pickup-r2.md",
    "plan/2026-11-10-118-routing-journal-plan.md",
    "plan/2026-11-10-118-target-refresh-review.md",
    "plan/2026-11-10-118-target-refresh.md",
    "plan/delivery-checklist.md",
    "plan/hosted-ci-receipt.json",
    "plan/hosted-verifier-initial-read-hold.json",
    "plan/post-ci-source-review.md",
    "retro/2026-11-10-118-journal-native-implementer-retrospective.md",
    "retro/2026-11-10-118-journal-store-implementer-retrospective.md",
    "retro/2026-11-10-118-routing-journal-implementer-retrospective.md"
  ],
  "id": 118,
  "issue": "https://github.com/kburson/aitm/issues/118",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M08] Service journal and claim order",
  "trips": []
}
---

# [M08] Service journal and claim order

[Issue](https://github.com/kburson/aitm/issues/118)

[GitHub issue #118](https://github.com/kburson/aitm/issues/118) · [Parent #100](../100/story.md) · [Accepted plan leaf M08](../100/plan/multi-project-usage-monitor-implementation-plan.md#m08-single-owner-journal-and-verified-revision-order)

**Required predecessors** [M07a #117](../117/story.md), [M07b #182](../182/story.md) and [M07c #194](../194/story.md).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M08. Single-owner journal and verified revision order

**Files** Create `S/monitor_journal.py` and `T/test_monitor_journal.py`.

**Contract** `RoutingJournal.reserve(candidate: RoutedRevision, progress: StreamCursor) -> ClaimDisposition`. Take a stable per-user coordinator lease. In one transaction reserve the canonical observation’s only project and retain normalized pending revision and replay cursor. A causal successor can supersede the current revision. Identical or proven older revisions have no additive effect. Incomparable content becomes disputed. `RoutingJournal.record_disposition(change: VerifiedRouteDisposition) -> JournalChange` records a causal scope conflict, coverage change or folded-usage replacement against the affected keys. Preserve prior views. A superseding covering representation and the withdrawal of its children must share a single publication change.

- [ ] Write `test_competing_project_claims_cannot_double_charge`, `test_causal_revision_survives_stale_replay_after_restart` and `test_reservation_and_cursor_commit_together`. Assert provider archive copies keep one canonical key, a distinct verified retry keeps its own key, and an injected rollback leaves no partial claim or cursor movement.
- [ ] Run red. Implement private keyed journal and lease. Run green with `test_ledger.py`. Commit M08.

The [accepted split](plan/2026-11-10-118-m08b-revision-disposition-split.md) retains #118 for transactional first claims and replay. [M08b #199](../199/story.md) owns verified causal order and dispositions. Both gate #119. [Split receipt](plan/2026-11-10-118-m08b-split-receipt.json).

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

