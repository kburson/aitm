# #1455 · Migration and activation

#1458 is retired as superseded. Its migration and activation work belongs to #1455. No delivery credit. Keep the [original migration requirements](https://github.com/kburson/aitm/issues/1458) and evidence. #1459 requires verified activation under this epic.

1. Disconnected checks passed for tracking publication (#1478), first-attempt Review (#1479) and pre-code draft pickup (#1480). [PR #1483](https://github.com/kburson/aitm/pull/1483) delivered #1481 and #1482. [Proof and limits](disconnected-results.md).
2. With separate live approval, freeze writers, verify backup and recovery, rehearse the migration, land the reviewed configuration and publish once. Verify history, installation, tracking and Project 24 before resuming writers.
3. With separate approval and feature budget, deliver the Blocked-By preview (#1459) and its parent (#1460). No separate hosted pilot.

The [migration design](../../1458/design/migration-only.md) and [procedure](../../1458/plan/migration-only.md) remain the technical record. Carry forward their migration checks. Replace the step requiring #1458 to deliver itself with independent verification of the installed repository and published tracking under #1455. Old ref pins and time allowances do not transfer as live approval.

## 28 December 2026 · Installed tracking

Kendrick authorized backup, migration, verification, switching tracking and removal of closure signatures. Codex ran the migration. This supersedes step 2 above.

- [#1485](https://github.com/kburson/aitm/pull/1485) preserved the historical record. [#1486](https://github.com/kburson/aitm/pull/1486) declared the input. [#1487](https://github.com/kburson/aitm/pull/1487) enabled unsigned closure and hosted tracking. All three passed CI and independent review.
- Restored the backup before publishing. Planning advanced from [92c1f593](https://github.com/kburson/aitm/commit/92c1f59324d08a97674b23a0baaecf64558a80e2) to [724cf89f](https://github.com/kburson/aitm/commit/724cf89fa446677ee2ffd75d384738efc5dcecb0) in one migration commit. An independent fetch matched the exact rehearsal tree and receipt. All 13,488 files were accounted for, including 3,455 archived originals. All 843 stories matched. The 52 prior reservations blocked duplicate issuance.
- The two GitHub accounts agreed on 869 issues, 869 Project 24 items and 23 fields before and after migration. The 26 items outside planning stayed outside it. Historical records #594 and #595 remain read-only. #1458 remains retired without delivery credit.
- Use installed AITM for tracking. The two legacy Blocked-By writers remain disabled because their parser expects the old story format. Normal PR review and CI remain in place.
- For closure and audit, omit the schedule signature and signing keys. Record the acting session, retrospective and verified changes. The disconnected child and parent each passed 14 checks, made six changes and produced one audit commit. Recovery after two writes and repeat execution produced no duplicates. Missing and stale evidence stopped the parent without writes.

#1455 stays in Dev. The live Blocked-By preview #1459 and parent #1460 remain outstanding.

## Incremental validation

[PR #1490](https://github.com/kburson/aitm/pull/1490) was merged and installed for [#1489](https://github.com/kburson/aitm/issues/1489). AITM verified the existing planning history under the new code. Subsequent updates check each new commit from that verified point. The timing and readback evidence belong to #1489.
