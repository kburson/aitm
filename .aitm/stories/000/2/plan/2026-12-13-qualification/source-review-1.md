[21:50:45]
**#228: FAIL. #229: PASS with conditions. #2: FAIL, blocked on #228.**

**#228 blockers**
1. **The alias test proves nothing.** In `draft_and_usage`, `source.alias(...)` returns the integer 2. The code then builds `first` and `same` with story=2, so they are identical. `_resolve_identity` only dedupes equal inputs, and the draft identity never reaches the reader. The test would pass with no alias handling at all. Feed it an observation that carries the real draft identity. It must resolve to #2 once, and the scope switch must follow.
2. **The conflict and unlinked-overlap holds aren't exercised.** The results cite "A/B tests" with no test IDs, and those tests aren't in the reproduce steps or the four tests. The "unlinked" case in `exercise_publication` is only a source-string mismatch, not an overlap. Add a conflicting-alias control and an unlinked-overlap control. Alternatively, cite the specific tests and attach their run output.

The rest of #228 holds up:
- The packet verifies all 3,144 input bytes, both pins, and the 10,605,711 ms Partial and 774,000 ms values.
- The split arithmetic checks out: 7,911 / 4,093,151 and 3,911 / 4,097,151.
- Validation runs before `RefUpdate`. Partial publication is held, and interruption before and after the commit is covered.
- Retry is idempotent and a stale retry is refused. Fresh-clone agreement and the undeclared-apply refusal are covered.
- The reader admits only the two hard-coded proof sets. That is by plan, but the results should say it demonstrates the mapping rather than a general mechanism.

**#229: PASS.** The five registration digests match the matrix. Each story's total (the parts sum to the direct figure) and the 2,063,915 + 733,118 = 2,797,033 total are consistent. The controls match 195/135/165/10/25/20. Elapsed measures are Unknown as required. Conditions before closing:
- The six C01 cases are only cited from the intake `timing.txt`. Add `timing.py` to the reproduce steps and attach output from the final run.
- `native()` skips non-agent-turn records with `continue`, so `native.json` doesn't enumerate the gaps the results claim. Add gap counts and kinds.
- Core eligibility uses the unit-test producer contract, and the source sha256 is only format-checked. Say so in the closure comment. The exclusion of other hosts is a scope statement, not a tested negative.
- `fixed()` and `PYTHONPATH` always point at `reader`. The `proof` clone's reader code is never verified as clean bc8063b. Only its data is compared.

**#2: FAIL.**
- It cannot close before #228.
- The results don't document the recheck of the 22 delivery receipts or the linked owner decision in each issue.
- Closure and board readback come after acceptance.

Rerun after the #228 fixes, then re-review. The handoff to #247 is otherwise sound.
