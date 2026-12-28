---
{
  "blocked-by": [
    115,
    120,
    304,
    325,
    326,
    330,
    331,
    335
  ],
  "blocking": [
    123,
    125
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/coordinator-independent-jit-r2-121.json",
    "attachments/timing/coordinator-jit-recovery-triage-121.json",
    "attachments/timing/coordinator-stop-feasibility-121.json",
    "attachments/timing/full-auto-coordinator-jit-1-121.json",
    "attachments/timing/full-auto-m11-refine-1-121.json",
    "plan/2026-11-15-121-coordinator-jit-recovery.md",
    "plan/2026-11-15-121-grok-guarded-delivery-amendment.md",
    "plan/2026-11-15-121-grok-prospective-enrollment-amendment.md",
    "plan/2026-11-15-121-grok-scope-marker-amendment.md",
    "plan/2026-11-15-121-root-watch-coordinator-jit.md",
    "plan/2026-11-15-121-stop-recovery-proof.md",
    "plan/2026-11-15-121-watch-coordinator-refine.md",
    "plan/2026-11-15-121-watch-inventory-coordinator-split-r2.md",
    "plan/coordinator-independent-jit-r1-receipt.json",
    "plan/coordinator-independent-jit-r1.md",
    "plan/coordinator-independent-jit-r2-receipt.json",
    "plan/coordinator-independent-jit-r2.md",
    "plan/coordinator-project-planning.json",
    "plan/grok-delivery-amendment-independent-receipt.json",
    "plan/grok-delivery-amendment-independent-review.md",
    "plan/grok-delivery-split-native-readback.json",
    "plan/grok-journal-and-capture-proof.txt",
    "plan/grok-journal-boundary-probe.json",
    "plan/grok-marker-exact-source.txt",
    "plan/grok-marker-refine-project.json",
    "plan/grok-prospective-enrollment-independent-receipt.json",
    "plan/grok-prospective-enrollment-independent-review.md",
    "plan/grok-prospective-enrollment-native-readback.json",
    "plan/grok-scope-marker-independent-receipt.json",
    "plan/grok-scope-marker-independent-review.md",
    "plan/grok-scope-marker-native-readback.json",
    "plan/m11-independent-refine-r1-receipt.json",
    "plan/m11-independent-refine-r1.md",
    "plan/m11-independent-refine-r2-receipt.json",
    "plan/m11-independent-refine-r2.md",
    "plan/m11-split-native-readback.json",
    "plan/post-inventory-grok-probe.json",
    "plan/refine-actual.json",
    "plan/refine-recovery-board.json",
    "plan/wake-park-project-refine.json"
  ],
  "id": 121,
  "issue": "https://github.com/kburson/aitm/issues/121",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M11] Root watches and coordinator",
  "trips": []
}
---

# [M11] Root watches and coordinator

[Issue](https://github.com/kburson/aitm/issues/121)

[GitHub issue #121](https://github.com/kburson/aitm/issues/121) · [Parent #100](../100/story.md) · [Accepted plan leaf M11](../100/plan/multi-project-usage-monitor-implementation-plan.md#m11-shared-root-watchers-and-coordinator)

**Required predecessors** [M05 #115](../115/story.md), [M10 #120](../120/story.md), [isolated source issuer #304](../../003/304/story.md).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M11. Shared root watchers and coordinator

**Files** Create `S/host_watch.py`, `S/monitor.py` and `T/test_monitor_watches.py`. Add coordinator entry in `S/service.py` while keeping the old service interface available for rehearsal and rollback.

**Contract** `WatchSet.events(timeout: float) -> tuple[WatchEvent, ...]` and `Monitor.run_once(now: float) -> MonitorCycle`. Use checked ctypes bindings for Darwin FSEvents on a dedicated run-loop thread and Linux recursive inotify behind the same boundary. Include native resource ownership in the JIT split decision. Enroll new directories, invalidate stale locators after rotation, and request bounded metadata-first reconciliation after overflow or restart. Discover each authorized root once and reread only changed or due streams. Drain queued control commands through the coordinator, join scope proposals to native receipts before applying them, and return queued, applied or refused status. Exercise register, mark, handoff, dispose and park through their CLI paths, including a mismatched receipt and an unauthorized scope proposal.

- [ ] Write `test_watch_overflow_and_nested_rotation_reconcile`, `test_shared_root_enumerates_once_for_many_projects`, and `test_unchanged_parked_payload_is_not_read`. Verify a changed parked source wakes independently and a lost root becomes a coverage gap. Write during suspend or watch loss and recover on wake or bounded fallback without a queued event.
- [ ] Run red. Integrate scheduler, discovery, route decisions and guarded delivery. Run green with `test_monitor_scheduler.py`, `test_scan.py` and real watch probes. Commit M11.

## Refine

The native Close records for #115, #120 and #304 release M11 at Rank 250. [Root watch and coordinator refinement](plan/2026-11-15-121-watch-coordinator-refine.md) is queued for its initial independent review.

Independent Refine held the integrated proposal because current admission rereads parked sibling transcripts. [Independent result](plan/m11-independent-refine-r1.md) · [Three-leaf recovery proposal](plan/2026-11-15-121-watch-inventory-coordinator-split-r2.md).

## Accepted coordinator scope

[#325](../../003/325/story.md) and [#326](../../003/326/story.md) are verified native prerequisites. #121 owns coordinator integration, native command application and the dormant compatibility-preserving service entry. [Accepted amendment](plan/2026-11-15-121-watch-inventory-coordinator-split-r2.md) · [Native readback](plan/m11-split-native-readback.json).

## Accepted Grok prerequisites

[#329](../../003/329/story.md) qualifies selected Grok capture. [#330](../../003/330/story.md) depends on it and blocks #121 until verified Grok journal delivery closes. [Accepted amendment](plan/2026-11-15-121-grok-guarded-delivery-amendment.md) · [Native readback](plan/grok-delivery-split-native-readback.json).

The ordered Grok capture callback and missing-callback refusal are specified in [#329’s recovery JIT](../../003/329/plan/2026-11-15-329-positive-grok-capture-jit-r2.md). #121 owns supplying it from the running coordinator.

[#331](../../003/331/story.md) owns prospective Grok enrollment and blocks coordinator integration. [Exact native graph](plan/grok-prospective-enrollment-native-readback.json).

Apply the exact authorized #117 receipt verifier in the #329 capture callback for each approved source and live profile generation. The new [#329 independent source recovery](../../003/329/plan/grok-capture-independent-source-r2.md) and its same-writer wrong-verifier test bind this #121 integration obligation.

[Exact coordinator JIT](plan/2026-11-15-121-root-watch-coordinator-jit.md) enters independent review after verified delivery of #330 and #331.

## Coordinator JIT hold

[Independent JIT R1](plan/coordinator-independent-jit-r1.md) held the missing production-independent Grok marker receipt join. [Exact source](plan/grok-marker-exact-source.txt) also verifies the existing scheduler park branch and the disposition-only viewer. [Proposed marker receipt amendment](plan/2026-11-15-121-grok-scope-marker-amendment.md) enters independent review.

[#335](../../003/335/story.md) owns the authenticated Grok scope marker receipt and blocks coordinator integration. [Exact native graph](plan/grok-scope-marker-native-readback.json).

## Coordinator JIT recovery

[Independent JIT R2](plan/coordinator-independent-jit-r2.md) returned **PASS** against trunk `755fa2ece56cfa8c70a460b269d947ec6e958b2f` and the exact planning evidence snapshot `dcee3efeda7c17a80dd28f73c07a9aab49afe5fb`. The reviewed behavior refuses unverified v1 Stop frames and preserves admitted Change, keyed Park, and bounded watch and timer reconciliation. Apply the Develop conditions in the verdict within the three-file scope and four-hour cap. [Review receipt](plan/coordinator-independent-jit-r2-receipt.json) · [Timing receipt](attachments/timing/coordinator-independent-jit-r2-121.json)

The delivered Registry invokes its Grok callback with `(change, active, pending)`. The coordinator callback selects the matching locators and forwards `(change, locators, active, pending, inventory=inventory)` to the bound ScopeState method. Keep the first RED for this wiring. The pinned trunk lists neither `monitor.py` nor `test_monitor_watches.py`.

## Disposition

**Not delivered.** The global root watches and coordinator are outside the session-owned scope. Explicit enrollment and exact recovery carry forward in #457.

GitHub closed this issue as Not planned and Project 24 records the terminal state as Done. [Approved #455 assessment](../../004/455/attachments/100-child-assessment.md) · [Successor epic #456](https://github.com/kburson/aitm/issues/456).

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

