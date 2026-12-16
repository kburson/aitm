[12:34:14]
VERDICT: PASS

I reviewed the supplied diff and documents only. I ran nothing; CI results below are the supplied data, not mine.

**Scope reviewed:** #1205 only. That is `metrics/shared.py`, the roster/allocator hook in `metrics/reduce.py`, and `tests/unit/test_metrics_shared.py`, checked against the story criteria, spec C and the plan's #1205 section.

**Requirement fit**
- **Once, at the narrowest common owner:** `shared.allocate` computes the deepest common ancestor of the consumers. It emits one owned slice and keeps the consumers as references (`shared.py` `paths`/`common`/`owner`). `test_batch_retry_and_duplicate_export` and `test_nested_owner_with_concurrent_coordinator` assert effort = H once, and 2 once nested.
- **No equal split:** a split applies only if its digest is in `approved`. It must also pass `_partition`: original equality, contiguous positive intervals that exactly cover the row, parts only to consumers or owner, and exact integer-tick conservation per (basis, currency, price). Otherwise the row falls back to the owner and consumers get `unallocated_shared`. The parametrized invalid-partition test covers short and long intervals, a foreign story, and token, money and currency mismatches. The two-approval test covers ambiguity. All six children come out unknown, and the parent is exactly H.
- **CI and effort:** CI rows without an actor never enter effort. The `reduce.py` addition feeds them to in-flight spans only. The test shows `ci` = 30 ms, effort = H, and Actual = 2H.
- **Rerun versus duplicate:** this is decided by occurrence ID. Identical replays collapse. Conflicting bytes under one occurrence are quarantined with `receipt_conflict` on every scope and a timing gap. A distinct occurrence and attempt (the retry) is counted.
- **Original inventory before slicing:** the roster engagement spans are differenced against accepted original rows. Truncated or missing receipts hold effort (`test_known_work_cannot_disappear_from_root`).
- **Exclusive claims:** they are re-checked after ownership moves. The root union survives and the affected children are flagged. Sibling and non-overlapping same-actor cases are tested.

**Alleged bugs checked against Python 3.13 and Pydantic 2**
- **Hashing:** `set(contributions)` and `set[Split]` are fine. Frozen Pydantic 2 models generate `__hash__`, and every field is a tuple, string or int.
- **`sorted(groups.items())`:** keys are unique, so the sets are never compared. Not a bug.
- **`_owned` uses `model_copy(update=)`, which skips validators:** this is true Pydantic 2 behaviour but not a defect here. Each updated field is already established. The story is a consumer or the owner of the validated tree, the interval is contiguous and positive, and the quantities are validated `Part` objects.
- **`_totals` integer scaling:** `DecimalText` allows at most 18 fractional digits, so `ljust(18, "0")` is exact and no Decimal context rounding applies. The 38+18-digit test value is handled correctly.
- **Lazy `from .reduce import …`:** there is no import cycle with `reduce` importing `shared` at module level. It is a design smell only (see below).

**Evidence**
- Hosted checks on the exact head, as supplied, were all green or intentionally skipped. That covers Core unit, git shards, wheel, coverage floors and the integration cap.
- The 24 new cases match the count claimed in the checklist. I counted 24 in the diff.
- The local figures cannot be reproduced from the supplied material: 4,609 and 263 tests, 150/150 lines, and the 1,000-case oracle. The checklist also says an installed run "began before the final refinement." I treated hosted CI at the exact head as the evidence and the local counts as unverified claims.
- Passing tests do not show completeness. The remaining gaps are listed below, and none is blocking.

**No material blocker found.**

**Optional improvements (non-blocking)**
1. `reduce_scope(..., roster=…)` with no plans raises `ValueError("allocation requires effective plans")` from `allocate` (`shared.py`). It fails closed, but returning a typed `missing_plan` gap would match the reducer's other behaviour. No test covers it through `reduce_scope`.
2. `consumers` is never required to relate to the row's recorded scope. For example, a row recorded at story 3 with consumers (5, 6) is owned at 1. Child 3 is flagged only indirectly through `missing_assignment`. Require the recorded scope to be an ancestor of the owner, or to be a consumer, or add a test that pins the current behaviour.
3. An approved split that omits some consumers gives those consumers no `unallocated_shared` gap, because the residual stays at the owner. This matches the plan ("evidenced residual at the owner"), but a test and a docstring line would stop it being read as an oversight.
4. Tests hand-build `Roster` and `EffectiveAssignment`. Add one test that feeds real `roster()` output into `allocate` and `reduce_scope`.
5. The duplicate trace is available only from `allocate().duplicates`. `reduce_scope` dedupes with `set()` first and `Reduction` does not carry the trace. Surface it at the integration point (#1207).
6. Money quantities are checked at the slice level only. Pricing through the reducer is correctly left to #1206.
7. `shared.py` imports the private `_exclusive_conflict` and `_validate_plans` from `reduce.py`. Moving them to a shared validation module would remove the lazy import.
8. The checklist's coverage gaps (2 lines and 4 branches uncovered in `reduce.py`) are not identified. Confirm none of them sits in the new `roster`/`allocate` hook or the `_FLIGHT` addition.
