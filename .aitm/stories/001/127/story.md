---
{
  "blocked-by": [
    126
  ],
  "blocking": [
    128
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 127,
  "issue": "https://github.com/kburson/aitm/issues/127",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M17] Privacy and scale integration",
  "trips": []
}
---

# [M17] Privacy and scale integration

[Issue](https://github.com/kburson/aitm/issues/127)

[GitHub issue #127](https://github.com/kburson/aitm/issues/127) · [Parent #100](../100/story.md) · [Accepted plan leaf M17](../100/plan/multi-project-usage-monitor-implementation-plan.md#m17-cross-project-privacy-saturation-and-scale-proof)

**Required predecessors** [M16 #126](../126/story.md).

Use the complete [NA-1 acceptance case](https://github.com/kburson/aitm/blob/be326aa06bbf0180969ecadb8df74cf4a37a62c4/.aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md#native-acceptance-case-na-1).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M17. Cross-project privacy, saturation and scale proof

**Files** Create `T/test_monitor_integration.py` and allowlisted two-project fixtures under `T/fixtures/monitor/`. Add sanitized work counters in `S/monitor.py` only where the verification needs them.

- [ ] Write `test_two_projects_same_issue_distinct_routes_and_three_roles`, `test_sentinel_secrets_never_persist_or_cross_export`, and `test_two_active_and_fifty_parked_with_one_changed_source` and `test_hookless_grok_beside_unqualified_shared_root_source_exports_no_sibling_data`. Include all NA-1 outcomes. Check actual persisted wake, hold, journal, witness, ledger, report and export data against field allowlists. Assert no unapproved path, raw provider ID or sibling identity in the emitted artifacts and no unapproved raw path in repository-visible files. Measure zero unchanged parked payload reads over a healthy reconciliation and constant root discovery count as project count increases.
- [ ] Run red if the proof finds a gap and return the fix to the owning leaf before continuing. Run all locked tests and Ruff. Capture workload read counts, latency, CPU and memory. Record release budgets from evidence. Commit M17 evidence and tests.

## Disposition

**Not delivered.** The narrow privacy, replay and concurrent-writer proof carries forward in #457. The parked-project and global scale workload is retired.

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

