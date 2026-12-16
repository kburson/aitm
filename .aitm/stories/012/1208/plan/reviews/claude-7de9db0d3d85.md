[15:59:08]
VERDICT: PASS

I read the diff and supplied documents only. I ran nothing, and the CI results are the author's and hosted claims, not mine.

**Scope.** #1208 owns the field mapping, staging from a pinned report, protection of December 15 and legacy rows, half-even rounding, interrupted writes, conflict handling, replay, rollback and readback. This is checked against `packages/aitm-github/src/aitm_github/metrics_projection.py`, `project.py`, `host.py` and `tests/test_metrics_projection.py`.

**Why I found no material blocker**

- **Rounding is correct under Python 3.13.**
  - `Decimal.quantize` with no `rounding` argument uses the active context. The code sets `ROUND_HALF_EVEN` in `localcontext` (`metrics_projection.py`, `preview`).
  - 180 ms is exactly 0.00005 h, so half-even gives 0.0000. 540 ms is 0.00015 h, which gives 0.0002. Both match the test expectations.
  - The 40-digit division cannot cause double rounding. Any non-tie value is at least 1/360 of a unit from a tie, far above 1e-36.
  - Zero is handled with `is None`, not truthiness. A verified 0 therefore publishes, and a missing value stays absent.
- **The Pydantic and type semantics hold.**
  - `Measure` (`contract.py`) uses strict mode, so `True` cannot pass as an int, and duration values must be int.
  - `_well_typed` requires `type(v) is Decimal` and finite for NUMBER fields. This blocks `False` as a stand-in zero, even though `Decimal(0) == False` is true in Python. The stage-skip comparison `values.get(key) == target.get(key)` therefore never sees a bool, because `_position` runs `_well_typed` first.
  - `model_copy(update={"digest": ...})` skips validation, but the digest comes from an already validated pin, and the test for cross-scope rollback confirms scope fields still must match.
- **Recovery logic holds up under my reading.**
  - `stages()` gives one field edit per receipt, the intent at index 0, pending first and current last.
  - `_position` demands that the last receipt's plan equals the plan and that the board values equal `stages[last.step]`. A manual edit, a stale plan or a superseded complete publication therefore holds.
  - Rollback steps (`range(max(0, step-1), -1, -1)`) are correct for forward-at-0, forward-at-k, interrupted-reverse and fully-reversed states. The `step 0` release receipt fixes the earlier review finding.
  - The `reversed_plans` trimming by `released.sequence` correctly follows nested reversals back to the last owner.
  - A fully reversed plan cannot restart, because its `sequence` no longer equals `len(history)`.
  - `publish` re-reads after every commit and compares the whole `Board`, including authority, so mid-run supersession holds before the next effect.
- **The billed-cutoff finding is fixed.** `preview` blanks Cost unless `row.cutoff_ms == report.cutoff_ms` and the currency matches. Both outcomes are tested (`test_earlier_billed_cutoff_clears_previously_complete_cost` and the exact-readback case).
- **Evidence is consistent where I can check it.**
  - The 31 v2 tests I counted match the claim.
  - The receipt counts (12 root and child, 10 partial, 12 billed) match the stage arithmetic: pending, intent, one revision field, three fields per complete number, two for a blank one, and current.
  - The 8 agent-ms → 0.0000 line is correct arithmetic.
- **Boundaries and requirements.** The metrics state label alone never establishes freshness. `current()` is required, and the README says so. The legacy-writer recheck in `tools/story_dashboard/board_delivery.py` closes a read-time ownership loss, with a test and a catalog entry.

**Unverifiable from the supplied material**

- The rest of `board_delivery.py`, such as per-mutation ownership checks, is not shown. I am relying on the existing test name for that.
- The CI step "Verify installed provider against candidate Core metrics" runs the test file under `PYTHONPATH` set to Core source. Whether pytest imports `aitm_github` from the wheel rather than `src` depends on pytest path config I cannot see. The step's name claims more than I can confirm.
- The fixture digest prefixes in the README log cannot be checked here.

**Optional improvements (not blockers)**

1. **Skipped revisions.** `_hold` requires `report.predecessor` to equal the last published plan, and a complete superseded plan cannot be rolled back. If r2 is sealed but never published and r3 names r2, the board stays held at r1, which still reads "current". Let the host supply intermediate pins, or document the operator path.
2. **Cost reason.** Cost with a usage watermark earlier than the report cutoff is blanked with coverage `unknown`, so the reason is lost. Billing watermarks rarely equal the report cutoff, so Cost will often be blank in practice. Surface a reason such as `stale-watermark`, or label the coverage `partial`.
3. **Broad `except ImportError`** in `project.metrics_preview` maps any import failure, including a missing `rfc8785`, to "requires Core metrics v2". Narrow it to `aitm_core.metrics`.
4. **Missing negative tests.** There are no cases for two billed rows in different currencies, an effort cutoff differing from the report cutoff, or an extra non-metrics field on a Board. Currently any such field must be `str` or the board is held as "estimate".
5. **Provenance is a single board-level string.** Per-field provenance would make the December 15 protection more explicit.
6. **Receipt size.** Each `Receipt` embeds the whole `Preview`, including raw report bytes. This is fine for fixtures but would need a digest reference in a real journal.
