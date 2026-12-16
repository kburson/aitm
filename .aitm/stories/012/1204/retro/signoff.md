## 2026-12-16 · #1204 implementation retrospective and signoff

**Agent** Codex worker `metrics1204`, implementation owner for #1204.
**Attempt** Third implementation candidate, after two corrective passes, delivered through [PR #1220](https://github.com/kburson/aitm/pull/1220).
**Verdict** PASS with high confidence for the Core strategy and attribution scope.

I verified that merge `f0ef06ed3959de557d4f419bfdea2dd3849c7682` at 19:38:26 UTC has first parent `bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7` and second parent equal to reviewed head `bf99c195543ed2322940019ea7a128b015d636c8`. Both have tree `12ce2cd80e07f3a37b2ce8907f821cfe2fcf928a` and an empty tree diff. I read the third independent Claude source review, which passed without running tests. The coordinator verified remote delivery and 29 hosted successes. I did not independently inspect the hosted rerun or establish the origin of the earlier Usage failure.

### Design, plan and evidence

The implementation follows #1199 design sections A and C and the #1204 plan. Core selects the pinned revision effective at dispatch, checks predecessor receipts, and compares actual roster histories and engagement with planned ownership, gates and isolation. Shared, staged, sequential and isolated parallel work are distinguished. The sanitized plan and expected discrepancy report live in `packages/aitm-core/tests/fixtures/metrics-strategy.json`. With identical board times, the six shared-checkout children remain unknown under partial and full activity. All six isolated workers qualify with independent engagement evidence.

I ran 66 focused tests and 4,639 locked Core unit tests successfully. Strategy and roster together covered 394/394 statements and 158/158 branches. Core Ruff check and format passed across 617 files. The staged diff check passed. The superseded broad local suite does not count as final-candidate evidence.

### Misses and lessons

My initial implementation labelled a shared batch without holding its child allocations and rejected valid historical predecessor receipts. The next candidate selected the latest accepted revision too early and allowed an abandoned dependency to be retried across unrelated work. The final pass reproduced nine failures and aligned dispatch and #1203 roster replay on a single rule. A replacement may change actor but must change attempt and retain story and role. Late release recovery remains tested.

Future tests should exercise both sides of effective timestamps, each rejection condition independently, and authentic reader output before signoff. Synthetic chained records, producer checkpoints and the real roster reader exposed interface assumptions hidden by constructed rosters. The final tests include two-producer ties, unclear order, revision-spanning assignments and historical drift. Complete branch coverage still leaves individual compound conditions to test separately.

### Limits and handoff

#1207 must authenticate combined cross-revision histories and complete predecessor evidence. The cross-revision fixture exercises a supplied combined view only. A missing later abandonment can leave a same-group start looking sufficient at dispatch. Identical duplicate receipts currently fail closed. The host must authenticate pin metadata separately from the plan digest. Assignments crossing a revision boundary remain held. Workspace enforcement specifically covers the dev role. The strategy checks declared gate names and does not verify review or test completion. The shared retry correction touches #1203 and should be communicated to its owner. This signoff does not establish live enrollment, independent #1210 qualification, publication, or epic completion.

### Partial timing

On 2026-12-16 UTC my observed implementation windows were 18:00:02–18:04:53, 18:17:52–18:20:01 and 19:19:36–19:22:39. Signoff verification began at 19:38:46. These windows include tool waits. The earlier broad run began around 18:02:36 and continued unattended between intermittent checks. I observed no owner wait within my implementation windows. These partial observations cannot establish continuous engagement, exact agent-hours, or delivery acknowledgment.
