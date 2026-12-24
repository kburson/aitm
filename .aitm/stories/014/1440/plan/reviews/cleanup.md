# Three-phase cleanup review

Both reviewers accepted [the shared plan](../cleanup.md) and its three story scopes on 24 December 2026 before backlog creation. The reviewed SHA-256 is `3228426d8610c5f846a549881de779ac305e507d000a579bf292156f093a2c53`. The issue links and numbers were assigned afterward. The executable changes, individual story acceptance and candidate approvals remain outstanding.

| Reviewer | Disposition | Focus |
|---|---|---|
| Grok 4.7 High | Accept, no material blockers | Verified the phase boundaries, source matching, retirement gates and reversible changes. |
| Claude Opus 5.5 High | Accept, no material blockers | Verified dependencies, full inventory, dynamic and external callers, authorization and rollback. |

Independent direct CLI reviews used the same packet. The registered review utility reported APR_PRIMARY_AUTHORITY_UNAVAILABLE. These are recorded assessments with privately retained CLI responses, without a registered protocol receipt.

## Implementation notes from review

- Publish sanitized source comparisons and hashes. Keep absolute paths private. Bound observations to the exact installation tested. Verify expected exit codes and housekeeping counts against pinned evidence.
- Use a dedicated shell and the physical path of the isolated extension directory. Respect the reviewed skip rule. Keep temporary harnesses outside product test trees and store sanitized reproducible audit material under the Phase 2 planning record.
- Reconcile all tracked files even when a file warrants only a short classification. Record expected skips before comparing revisions. Include the seven packages Agent Cost, Core, GitHub, History, TIA, Usage and Viewer and identify any additions at execution.
- Record the baseline integration share using distinct collected test cases across the automation suite, counting a test once across repeated jobs. State any classification uncertainty. Never remove, relabel or dilute tests to meet a ratio.
- Explicitly exclude protected history, offline branches, installation anchors, signed records and the #1249 candidate from each implementation allowlist.

## Tracking

1. [#1440](https://github.com/kburson/aitm/issues/1440) documents the execution paths.
2. [#1441](https://github.com/kburson/aitm/issues/1441) follows #1440 and produces the audit.
3. [#1442](https://github.com/kburson/aitm/issues/1442) follows #1441 and requires individual approval of any cleanup candidates.
