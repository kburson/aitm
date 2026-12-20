# #1359 · Private journal qualification

[Approved plan](https://github.com/kburson/aitm/blob/969e5548f47719b40cfb3376c0061de2074c03d9/.aitm/stories/013/1356/plan/implementation.md) · [PR #1366](https://github.com/kburson/aitm/pull/1366) · [Trunk](https://github.com/kburson/aitm/commit/b765f986536433d66083cbbf339ed52d9ee975a9)

**Passed for the journal boundary.** The installed Core library reserves one attempt under the repository, issue, project UUID, cycle and check. It retains one outcome under a fresh challenge. A repeated request returns the original outcome or holds for conflict or uncertainty. The journal grants no credit and cannot launch work. The operator must preserve both private files. Losing or rolling back both together defeats local replay protection.

## Tests and review

- Baseline 5,018 Core unit tests passed. The initial journal test failed on the missing import. Three additional tests exposed malformed identifiers and fingerprints that could have persisted raw text. The final 5,050 passed, including all 32 isolated journal cases. Tests used temporary paths for both files. An absent selection reached no SQLite open. No automatic discovery. Lint, format, local type checks and the two new external call site registrations passed.
- Grok 4.7 accepted independent SAR and XPR on a80f8891d732d5b78a36870ce5c03c200b03f5ed and reviewed the supplied rehearsal without running it. Private receipt SHA-256 ba13aa5e6134714ba146d019f39f96e23635c550138f759f1f15d926754518e0.
- The first [coverage attempt](https://github.com/kburson/aitm/actions/runs/50642582153/attempts/1) failed in an unchanged Usage inventory test at its first metadata revalidation. The full [second attempt](https://github.com/kburson/aitm/actions/runs/50642582153/attempts/2) passed on the same commit. Root cause unconfirmed. No Usage or test expectations changed.
- [Final PR checks](checks.json) show 29 passes and 5 skips. [Trusted verification](verified.json) matched tree 0bd443520dac75d93ef3e5d2872ff0d37c386ea9. The integration parents matched 468f7aa886fbdf726f96e6196581346938575580 and a80f8891d732d5b78a36870ce5c03c200b03f5ed. [All six trunk workflows](trunk-jobs.json) passed.

## Installed rehearsal

Two fresh temporary directory pairs per build, run outside Git with the installed isolated interpreter and a disposable HOME. Every run used synthetic identities and outcomes. All six wheel hashes reproduced. Manifest SHA-256 for candidate 4800d0b736e15604a7c4403df16917cb0ea1bb2efe8aba544c3f64e11854cfe1 and trunk 20dccf9ed74b7d9d6a185f440cf4fa26a23685a996f100b19461b308938ddb4f. Checkout status, refs, anchor presence and GitHub CLI configuration metadata were unchanged by the exercise.

Each run observed owner-only 0600 files, one winner among two competing processes and exactly one result across five deliberate reservations. A failed outcome survived restart. Verification and replay preserved database bytes and modification times. Killing a child after reservation and another after producing a synthetic outcome left both claims held. A copied receipt, changed specification, missing database and rollback of the journal alone all stopped reuse.

No operator enrollment, live #1239 attempt, migration, lifecycle transition or synchronization by the journal. Validating underlying execution evidence remains #1360. Obtaining fresh observations for verification remains #1361. #1362 retains end-to-end qualification.

Manual signoff at 2026-12-20T15:34:58Z. Actual 0.3678 hours is partial elapsed status reconstruction from Dev at 2026-12-20T15:12:54Z, including waits. [Agent cost](agent-cost.md). #1356 remains open. #1360–#1362 remain in Backlog.
