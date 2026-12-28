---
{
  "blocked-by": [
    122,
    124,
    125
  ],
  "blocking": [
    127
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 126,
  "issue": "https://github.com/kburson/aitm/issues/126",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M16] Backup, legacy adoption and rollback",
  "trips": []
}
---

# [M16] Backup, legacy adoption and rollback

[Issue](https://github.com/kburson/aitm/issues/126)

[GitHub issue #126](https://github.com/kburson/aitm/issues/126) · [Parent #100](../100/story.md) · [Accepted plan leaf M16](../100/plan/multi-project-usage-monitor-implementation-plan.md#m16-coordinated-backup-legacy-adoption-and-rollback)

**Required predecessors** [M12 #122](../122/story.md), [M14 #124](../124/story.md), [M15 #125](../125/story.md).

Apply the accepted plan’s [legacy command surface after adoption](https://github.com/kburson/aitm/blob/be326aa06bbf0180969ecadb8df74cf4a37a62c4/.aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md#legacy-command-surface-after-adoption).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M16. Coordinated backup, legacy adoption and rollback

**Files** Extend `S/backup.py`, `S/monitor_recovery.py`, `S/install.py` and `S/cli.py`. Add `T/test_monitor_cutover.py`.

**Contract** `capture_monitor_backup(store: MonitorStore, destination: Path) -> MonitorBackupReceipt` and `adopt_legacy(request: LegacyAdoption, receipt: MonitorBackupReceipt) -> LegacyBaseline`. Back up the journal, keys and ledger vector with pending routes. Verify the separate current recovery tail. Adopt the existing UUID, key, cutoff and ledger sequence under the original writer guard. Fence new projects behind proven enrollment baselines and reconcile provider activity during stop exactly once. `CutoverController.activate(request: ApprovedCutover, qualification: TargetQualification) -> ActivationReceipt` owns the ordered sequence. Confirm exact runtime and target qualification, verify independent recovery currentness, capture and verify the legacy backup, stop legacy collection, acquire the original guard, confirm the final checkpoint and frozen export, then verify the rollback bundle matches that stopped checkpoint. If the legacy writer advanced after backup, capture and verify a matching replacement bundle under the guard or refuse before schema migration. Record and transfer exact pending legacy commands and freeze ingress, then adopt the schema under the guard and verify the replacement in write-disabled readiness mode. Install production hooks only within the authorized cutover. Rollback removes exact owned hook entries and preserves foreign changes. If an owned entry cannot be safely removed, prove it inert under legacy service and record it. Enable writes only after the authorized cutover receipt binds those results. Before enabling writes, persist the adopted project ledger identities, head sequences and journal checkpoint as the rollback fence. Recovery checks the guarded durable project and journal state against that fence. A project commit beyond the fence is a write even if ACK or a separate marker was interrupted. Restore and restart legacy only when the absence of new durable usage writes and publication is proven. If a write exists or absence cannot be verified, preserve the state and require proven compatible rollback or forward recovery. A portable restore needs independently authenticated current-tail evidence outside the restored material.

- [ ] Write `test_cutover_first_report_and_fixed_export_parity`, `test_copied_pre_cutover_archive_cannot_reach_other_project`, `test_older_backup_before_handoff_and_accepted_export_holds_or_reconciles`, and `test_reversible_prewrite_failure_and_postwrite_forward_recovery`. Add `test_legacy_write_between_backup_and_stop_survives_cutover_failure` and `test_first_project_commit_without_ack_prevents_legacy_restore`. Add `test_pending_legacy_commands_apply_once_and_native_mark_remains_live`, `test_post_cutover_revision_updates_legacy_row_once`, `test_codex_counter_epoch_continues_across_cutover` and `test_legacy_restore_leaves_owned_hooks_removed_or_inert`. Verify frozen export bytes after each continuity case. Ambiguous lineage, mixed generations, missing independent tail and unverifiable post-fence state fail closed.
- [ ] Run red. Implement dry-run validation, staged restore and adoption checks. Rehearse on copied representative #83 state, including rollback before new writes and recovery of pending routes. Run green with `test_monitor_recovery_fence.py`, `test_install.py` and `test_export.py`. Commit M16.

## Disposition

**Not delivered.** The guarded legacy takeover and rollback are outside the session-owned release. The delivered read-only frozen legacy input remains available under #443.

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

