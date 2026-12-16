[12:17:35]
VERDICT: FAIL

Static read of the supplied diff and context only. I ran nothing, and the green hosted checks are taken as reported, not verified.

## Blocking defects

**1. A shared checkout with full evidence still qualifies for independent allocation (`strategy.py`, `classify`).**
- Same actor, same `workspace`, different stories only does `modes.add("shared_batch")`. It never calls `hold`.
- Trace the six dependent children: actor `w2`, workspace `single`, serial, each with engagement evidence, passing `board + direct.intervals`.
  - Every `_dispatch` check passes, and no pair of assignments overlaps.
  - Result: `eligible` is all six, `drift` is empty and `unknown_stories` is `()`. `modes` reads `("sequential","shared_batch")`, so the report is self-contradictory.
- Story AC3 says only the isolated-worker replay qualifies. Design C and the plan's #1204 and #1205 text say shared work is placed once and child effort stays unknown without allocation evidence.
- `test_identical_board_does_not_confer_independent_allocations` encodes the opposite for a partly evidenced run: `partial.eligible == ("a2",)`. The full-evidence one-worktree case is never asserted.
- **Fix:**
  - Hold same-actor assignments on a shared workspace across stories with `shared_work`, or require a declared shared-batch revision.
  - Add the full-evidence case, asserting `eligible == ()` and `unknown_stories == children`.
  - Correct the partial assertion.

**2. A prospective strategy change cannot admit any dependent work after it (`_matches`, `_dispatch`).**
- `_matches` requires `f.plan == p.revision`, and `_dispatch` always uses `revisions[-1]`.
- Predecessor receipts recorded under revision 1 carry revision 1's digest, so after a revision-2 pin they fail with `invalid_handoff`.
- Example: a3 depends on a2. a2 releases at t=20 under revision 1. A revision effective at t=50 is accepted. Dispatching a3 at t=60 is rejected, and the only escape is dropping the predecessor, which defeats dependency enforcement.
- The roster appears to share this limit. `roster._verify` binds every fact to one `plan.revision` and `at_ms >= effective_ms`, so revision-1 evidence cannot enter a revision-2 roster. I am inferring this from the supplied `roster.py` alone.
- The only mid-cycle test (`test_only_pinned_prospective_change_can_replace_owner`) swaps in a fresh assignment with no predecessors, so it never exercises this. The plan explicitly requires "Test a prospective change midway through a cycle."
- **Fix:**
  - Accept predecessor facts bound to any ancestor revision in the validated chain, with `at_ms` inside that revision's window.
  - Document that unchanged assignments must be restated verbatim, as `reused_assignment` requires.
  - Add tests for a dependent dispatch across a revision, and for a forged ancestor digest.
- This fails closed, so it is not silent corruption. It still defeats AC1's "allow a documented change in strategy."

## Python 3.13 / Pydantic 2 check

I found no defect that follows from language or library semantics:
- `set <= dict_keys` and `set.issuperset(list)` are valid.
- Strict tuple fields are satisfied because the code passes tuples.
- `model_copy(update=)` skips validation, but nesting into `Pin` revalidates it (`revalidate_instances="always"`).
- `Ref`'s regex accepts every reason string emitted.

## Evidence

- The 13 focused cases match the diff (10 functions, 4 of them parametrized).
- Local runs were admittedly taken before the last assertion was added.
- The 71/72 branch figure does not name the missed branch.
- Hosted checks are reported green on the tested merge, which cannot cure the two gaps above.
- Passing tests here do not show AC3 is met.

## Optional improvements

- For a non-root `scope.story`, `unknown_stories` includes out-of-scope sibling stories. It excludes `root` rather than `scope.story`.
- A retry reassignment to a different actor is labelled `staged`.
- The `sequential` label compares raw `at_ms` with `<=`. It ignores producer, causal order and precision, so equal-ms touching across clocks is labelled sequential.
- Two different actors with overlapping occupancy but disjoint engagement, outside a declared group, are not flagged.
- `Pin.digest` is recomputed from the plan, so it is tautological unless the caller supplies it independently. It does not cover `accepted_ms`, `actor` or `reason`. `admit` also takes unauthenticated `Fact` objects, which the docstring delegates to the host.
- The plan template is only a module docstring. A reusable template file would better satisfy "include a plan template."
- Review allocation and shared tests are checked only as a non-empty `gates` tuple.
- `_before` is imported from `roster.py` as a private name. Make it public or move it.
