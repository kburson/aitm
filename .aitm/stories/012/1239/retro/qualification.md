# #1239 · Private Core dependency export

[PR #1371](https://github.com/kburson/aitm/pull/1371) · [Integrated source](https://github.com/kburson/aitm/commit/e7423ac8712555a33785e199267167f8e95bad4e) · [Private contract](https://github.com/kburson/aitm/blob/e7423ac8712555a33785e199267167f8e95bad4e/docs/learn/private-dependency-export.md) · [Agent Cost](agent-cost.md)

## Viewer handoff

Use the private installed Core **0.1.0** artifact for revision `e7423ac8712555a33785e199267167f8e95bad4e`. Version alone is insufficient. Verify these SHA-256 values before consumption.

| Item | SHA-256 |
| --- | --- |
| aitm_core-0.1.0-py3-none-any.whl | `3e4e521da0e379da810ec6ac2d309bc66d7038125423b0216b8687fe2b0565e3` |
| aitm.private-dependencies/v1 schema | `73770cd8b93cfeff636d7572f11ecc8031202c1a8f90863b6f84aa8ea6618b1b` |
| Integrated private manifest | `303f3f960fbdd92f458bab277a8f1e7104af1613f1581289753c3fdbe8d33707` |
| Candidate private manifest | `97a18bc44090769b835291584247ef553e0498f9c4c256a45dc3f833c04003b1` |

The schema comes from sorted-key Python JSON serialization of DependencySnapshot.model_json_schema(). Candidate and integrated builds matched across six wheels. Several earlier build attempts stopped at the Usage or launcher guard. Rechecks found matching launcher paths and changing Usage data. Only completed builds with stable snapshots were used.

The private caller must supply a validated native Repository, independent tip and approved profile. Consume wire() before the old Viewer projection can discard declarations. Native event data is distinct from the v0 planning records used to track this work. No migration, UI change, public distribution or hosting. #1240 requires separate direction and its own TypeScript parity and refresh qualification.

## Evidence

- The first contract review requested an explicit order of holds before partial coverage. Grok 4.7 accepted the revised contract from both Core and Viewer perspectives. No separate human endorsement is claimed.
- The fresh branch review exposed omitted hint membership checks, multiple parent claims on an unresolved child and an oracle assumption about optional fields. Regressions now cover those cases. The qualification harness uses the existing filesystem adapter after an initial CI finding.
- The #1362 private installation inspected the original #1239 identity under #1 blocking #1240. The null-story draft and historical rank discrepancies received explicit independent acknowledgement. The original backlog state remained pinned through verification because this installed reader requires it. Original GitHub and planning identity, six file hashes, target board facts and local refs matched across the final cycle. No duplicate story or lifecycle was created.
- An earlier 5,128-pass cycle was superseded. The final cycle on `558a3e6edb9918d95dda91d24574fa75736f504c` had two claims and two passing receipts. Fresh verification returned current for identity and all 5,130 Core unit passes, with unchanged stores. Profiles retired, private records retained. Core collected 122 integration cases of 5,252 (2.32%). Twenty focused unit tests passed.
- The installed native Git exercise used synthetic graduation and relationship events. Story 2 kept blocker 1 with and without a reverse hint. Changed profile and stale source held. The existing Viewer check accepted index v1 and the unchanged ReadEvidence and IndexRow schemas.
- The [D2 harness](https://github.com/kburson/aitm/blob/e7423ac8712555a33785e199267167f8e95bad4e/tools/qualification/dependency_export.py) injected logical rows at the native fold boundary. It fed only the exported wire result to the existing Python projection. Nine exact maps, four admission holds and three scoped cycle holds matched all 16 cases, plus the withheld-hint variant. The native Git exercise was separate.

```text
boundary-cycle cycle
containment-conflict held
diamond matched
epic-gates matched
gate-cycle cycle
internal-cycle cycle
invalid-blockers held
missing-child held
missing-epic held
nested-boundary matched
outside-scope matched
partial-incoming matched
partial-outgoing-empty matched
partial-outgoing-known matched
restricted-intermediate matched
reverse-only matched
```

## Disposition

Grok 4.7 accepted SAR and XPR for the exact final head. The [coverage workflow](https://github.com/kburson/aitm/actions/runs/50718911440/attempts/2) passed on the same commit after an unrelated Usage inventory race. [PR checks](checks.json) · [Verified CI](https://github.com/kburson/aitm/actions/runs/50718911484/attempts/1) · [Trusted verification](verified.json) · [Six push workflows](trunk-jobs.json). Integrated tree `baa9275d42b264b866565f93a0a6107f073757b5` matched the verified tree.

Manual signoff 2026-12-21T03:25:23Z. Partial Actual 0.4953 hours covers the recorded implementation interval from 2026-12-21T02:55:40Z, including waits. Earlier investigation and unmeasured work are excluded.
