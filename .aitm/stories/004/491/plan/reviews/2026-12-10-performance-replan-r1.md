# Independent EP22 performance amendment review, round 1

Claude review session `096811d8-54b6-4964-acbf-be29fb5bfbad`. Draft supplied SHA-256 `5b9deab7bfdda6e25492bf660579f986bdd88da396b973eb8e16492d1bc97019`.

**FAIL.** The direction is sound, but the draft can't be approved as written. A bounded sixth predecessor can fit the C52 risk boundary, and an explicit whole-suite xdist command can fit the 10 s budget. As drafted, though, it leaves hidden prerequisites and scope changes, and it leaves the amendment and JIT boundaries blurred.

I only read files. I did not compute the sha256 of the draft, so `5b9deab…` is unverified. `.aitm/stories/004/491/plan/2026-12-10-integration-reservation.json` does match trunk `e7fd060` and tree `09eadf5` as the base. `.aitm/stories/004/491/plan/2026-12-10-upstream.json` shows #23, #56, #59, #60, #61, #62, #65, #66 and #67, all #68 blockers, closed, Done and ancestral to trunk.

## Required findings

**1. The sixth predecessor has no identity or contract.** (`.aitm/stories/004/491/plan/2026-12-10-performance-replan-draft.md:7-9`)
- It has no issue number, C-key, touched-path list, Test-first/Implement/Verify block, or Design/Plan scope entry.
- Every other child traces to the accepted plan at publication `0945941`. #491's `design-acceptance` covers only scope entry EP22, and #68's covers only C52. A new production-code leaf has neither.
- It will touch shipped read-route and Git-runtime source that earlier delivered leaves own (C49, C50, C51, C65, C78). The draft needs explicit path ownership and shared-file serialization, as C52 requires.
- C52 limits itself to "bounded lazy-import corrections". Batching or reusing Git ref and object facts is a substantive optimization, so it needs the new leaf and its own acceptance. Say that explicitly.
- Reuse within one invocation is not a cross-invocation cache, but the draft must make that boundary a testable gate. Name the negative tests: changed ref between reads, untrusted or unavailable state, stale or index-fallback, and the full C78 explanation with unknown and pending evidence kept.

**2. Ordering inversion for the copied-harness controls.** (draft line 13)
- The draft requires "both worker audit-guard negative controls from the copied installed harness" in #68.
- That harness, its manifest and its probes are C59's, and #69 (C59) depends on #68. #68 cannot consume what #69 produces.
- Either limit #68 to an in-source-tree negative control and move the copied-harness controls to #69, or reverse the dependency. Don't leave both as written.

**3. The xdist pin is unlisted scope.**
- C52's touched files are only `tests/performance/test_budgets.py` and `docs/learn/core-performance.md`.
- A repo grep of `pyproject.toml`, `uv.lock` and workflows finds no `xdist`. The baseline says the pin comes from "the Usage lock", which is a different lock. The "already in the lock" claim therefore doesn't hold for Core.
- Pinning it in the Core test toolchain edits toolchain files that other leaves own. Declare that, and sequence it.
- #69 also needs amended text. C59's harness installs "only the target wheel and test dependencies", so its runner and manifest must carry xdist. C60 reuses that manifest for the published wheel.
- The draft says #69 is unaffected apart from depending on #68. That is incomplete.

**4. The 10 s budget needs a declared fixture.** (`.aitm/stories/000/2/design/core-design.md:660`)
- The design says "Unit suite: under 10 s", and C52 says "launching its pytest command". Neither mentions workers or laptop hardware.
- The serial run takes 30.5 s, so the budget is met only through `-n 8`, in four samples on one M1 Max (about 8.0–8.4 s).
- Record this as an explicit design-interpretation amendment. Declare the core count the fixture needs, a minimum repeat count, and the margin rule.
- State that CI runners and the published-wheel lane record wall time but don't assert 10 s unless they are the declared fixture. Otherwise C59 and C60 would fail on 2–4 vCPU runners.
- Also require evidence of order and shared-state independence. Four runs don't establish that under `worksteal`.
- The phrase "Workers orchestrate tests from the controller" is garbled. The controller orchestrates and the workers execute.

**5. The feasibility case is thin, and the failure route has no consequence.** (draft line 7)
- `show` needs about 0.34 s of reduction and `explain` about 0.60 s, against roughly 0.08–0.11 s of measured eager imports. The rest would have to come from cutting 22 and 39 Git process starts.
- Git's in-process time (0.033 and 0.069 s) doesn't capture spawn cost, so the achievable saving is unproven. A 4-hour estimate is optimistic.
- The checkpoint needs a numeric pass criterion, for example a projected median under 150 ms with margin.
- The draft must also say that a failed checkpoint blocks #68, #69, #71 and #72 and does not relax any budget. Today it only says "return to epic planning".

**6. Stale and incomplete records if approved.**
- #491 `story.md` still lists children `[68..72]` and 15.5 h. The ledger (`.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md:36`) still lists five children, and `core-implementation-plan.md` lists C59's dependencies without the new key.
- The delivery condition for #71 and the "Linked PR, issue and board" readbacks need the new leaf. So do the #68 `blocked-by` edge (frontmatter plus GitHub), the epic estimate and the rank file.
- Reassess #68's 3 h and #69's 3 h. #68 gains command qualification, inventory-versus-CI-collection checks and a toolchain pin. #69 gains the xdist harness. Leaving both flat is unsupported.
- The 19.5 h total only equals 15.5 + 4, so it excludes any change to those two.

**7. Authority is not separated.** The draft says only "Pending independent review and current-base JIT" and that #72 is unaffected. Add an explicit boundary:
- **Amendment approval.** The owner or the accepted-plan authority approves the scope, estimate and dependency change. This review is advisory input to that approval. The draft names no approver. Approval creates the leaf and its edges and authorizes nothing else.
- **Technical JIT and Develop authority.** Each of the new leaf, #68 and #69 still needs its own Design/Plan acceptance, a JIT pinned to the then-current trunk and integration-branch base (`e7fd060` can move), a Develop transition, independent source review and tested delivery. The 0.5 h checkpoint is inside the estimate but still needs that JIT first. None of this is granted by approving the amendment.
- **Release.** Draft PR #1140 is a reservation and starts no clock. Trunk admission needs the #71 composed-tree proof, exact-tree CI and review, plus all sibling receipts. #72 needs separate authority for the exact version, source and expected artifact hash.

## Verdict on the criteria
- **C52:** preserved if findings 1, 4 and 5 are fixed. The 150 ms, 1 s and 10 s bounds and the full-explanation requirement are kept, with no waiver.
- **C59:** not preserved as written, because of findings 2 and 3.
- **C60:** preserved in principle. The released-wheel manifest and fixture-conditional 10 s rule need to be stated (finding 4).
- **EP22 acceptance:** preserved only after finding 6 is reconciled and finding 7 is recorded.

After revision, a re-review is warranted before the amendment is sent for approval.
