# #1082 Author retrospective

PR #1086 · Reviewed candidate `381fcd32fb7adb4fdf0127b0ce13a1d2ba3158f9` · Verified candidate tree `1e9fd8061bbe569eb1f8b84583b8842e4394dc8c`

The repair gives installed Spike authors a branchless lease with a retained participant and exact handoff history. Plan pickup uses the same lease generation for JIT, the attempt, and its first clock. Explicit same-attempt rework preserves that clock and requires the current lease.

The two-bare-repository witness exposed a gap the local installation masked. Cached hosted policy is deliberately stale. The final code obtains fresh policy before the ref lock and checks the literal refs, exact source commit/tree, and holder inside the mutation fence. The lost-ack and rewrite cases also clarified when a historical claim can remain in planning and when a current lease can be exposed. Authored sync can repin digests and revisions while the retained worktree and path names continue to define custody.

The replacement addresses the original source-review findings on mixed session evidence, explanation fallback, locked lease and store/ref checks, and missing native proof. Regression tests cover legacy membership, interruptions before append and after publication, code-review contamination of Spike rework, and generation-2 pickup. The exact candidate passed 3,326 Core unit tests, the native hosted Git witness, the #1045 Core coverage floors, and independent SAR. The witness verified shared planning, one attempt and clock at generation 2, and an unchanged code checkout and ref inventory.

PR #1086 landed on `codex/core-487-integration` at `65d746796dd7dd2e7e9fecf4fb9f8ba8134f5227`. The landed tree matches `1e9fd8061bbe569eb1f8b84583b8842e4394dc8c` and retains the reviewed base and candidate as its ordered parents.

**Signed Delivered** — Codex, #1082 implementation author · 2026-12-08 America/Chicago
