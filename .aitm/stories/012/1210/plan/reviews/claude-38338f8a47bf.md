[16:56:30]
VERDICT: PASS

This verdict covers source and controlled-case scope only. I read the diff and supplied documents and ran nothing. Live qualification stays HOLD with zero authenticated runs, so #1210's first acceptance criterion is unmet and the issue must not close on this PR. I found no confirmed source blocker.

**Arithmetic spot-checks** (`packages/aitm-core/src/aitm_core/metrics/qualification.py`, `worksheet`)
- 100 min with parked [0,10), owner [5,40) and CI [20,30): segments give parked 10, user-only 20 (10+10), Actual 70. This matches spec F.
- Cycles [0,10) and [20,30): gross 30, closed gap 10, Actual 20.
- Parked [17,32) and owner [0,50) over cycles [10,20) and [30,40): parked 5, user-only 15, Actual 0. This test clips deductions to the cycle windows.
- Parking only on a child, or an owner block only on a child: the parent stays at 100 min, because `own` filters on `r.story == story`.
- Six-actor matrix, including the 6.5 agent-hour coordinator case: effort sums per-segment `len(active)`, a set that counts one actor once. Wall time counts once per segment with any active actor. Overlap is effort minus wall, and unclassified is occupancy minus idle minus effort.
- Rounding: 180 ms gives 0.00005, which half-even rounds to 0.0000. 540 ms gives 0.00015, which half-even rounds to 0.0002. The localcontext sets prec 96 with half-even rounding.
- Tokens: 100 inclusive input less 40 cached gives 60 new, with cache write inside new. Estimate is (40·1 + 50·2 + 10·3 + 20·4)/1e6 = 0.000250. Ten new tokens at 2 per million give 0.000020.

**Python 3.13 and Pydantic 2 semantics**
- `Scenario.__value__` and `get_args` on a PEP 695 `type` alias are valid in 3.12+.
- `pydantic.ValidationError` subclasses `ValueError`, so `except ValueError` in `_verify` covers a `None` return from `authority.verified`.
- `decimal.InvalidOperation` is an `ArithmeticError`, so a malformed Decimal in a display payload is caught as `malformed_display`.
- The frozen `Verdict` dataclass holds a `dict`, but nothing calls `hash()` on it. Equality is all that is used.
- `model_copy(update=...)` skips validation, but only the tests use it, and they use it to build negative fixtures.
- Strict mode requires tuples in Python input. The tests pass tuples, and JSON mode accepts arrays.
- Concurrency uses prec 96 in the worksheet and prec 40 then quantize in `contract.py`. I checked double rounding: the nearest non-tie rational at 1e-18 granularity with denominators below 2^53 sits about 5e-35 from a tie, so the 40-digit pre-rounding cannot flip a result.

None of these gives a defect.

**Fail-closed behaviour I verified by reading**
- Unreleased assignments, missing cycle ends, reversed spans, unassigned engagement, parking with in-flight work and conflicting receipt IDs all raise.
- The report check rejects unsupported attribution, unexpected actors and claims over unknown values.
- Board and viewer checks reject wrong types, bools and non-finite values.
- `qualify` rechecks the original inputs rather than trusting caller-built verdicts. It needs one shared suite receipt and all three scenarios plus five controls, and it rejects reused pins.
- Live PASS is unreachable without an injected `Authority`, and the registration must be bound to `case_digest`.

**Required housekeeping before merge (evidence, not code)**
1. The qualification evidence cites verification and readback "at 6cdaa7969…" and a base of 083e544. The PR head is 38338f8 and the target trunk is 3c599d5. Restate the exact head, tree and base, and confirm the board and viewer parity was rerun against trunk code (#1208/#1209) as merged. Hosted CI at the tested merge covers the unit run but not the manual readbacks.
2. The billed viewer payload is listed as 35 measures against 26 for the other three cases, for the same timing. The extra 9 are unexplained. Explain or correct them.
3. The four controlled readbacks come from the coordinator's manual run and are not reproducible from this diff. The unit tests build their own board and viewer dicts from the report. A drift in the real `current()` or `project()` key names would not fail in-repo, only in the manual run. State that limitation in the evidence.

**Test gaps (non-blocking)**
- No positive case where a complete bill reaches the board with `usage_cutoff == cutoff_ms` and a matching `Cost`. The only billed receipt documents Cost as absent, so that board money path is unexercised.
- In `test_fail_closed`, the mutation loop asserts only `HOLD`, not the specific reason, so a wrong reason would still pass.
- The viewer interval check is tested only with empty intervals, not a 1 ms shift.
- There is no test that a zero-actual or no-worker case suppresses the ratio.

**Optional improvements**
- The `interruption` and `post_merge_retry` controls are checked only as receipt digests supplied by the Authority. `independent_review` has no actor on the span, so independence rests on the receipt. Direct, shared and descendant views are never compared against evidence unless `shared_children` is set. Only the inclusive views are verified.
- `Evidence.digest()` depends on row order, so a reordered but identical export gives a spurious `receipt_mismatch`. This is safe but noisy. Sort by id before hashing.
- The engagement and idle containment check requires a single assignment row. A reassignment with a new ID, split mid-engagement, falsely holds as `outside_assignment`. Check against the actor's union of assignments for that story instead.
- An Authority that raises something other than `ValueError`, `TypeError` or `OSError` crashes `compare` rather than producing a hold. This is still not a PASS, but catching it gives a reasoned hold.
- Board and viewer extras, such as an `Estimate` field or unknown row keys, are ignored in controlled `compare`. A live run catches them through `case_digest`.
- The #1210 plan asks for latency, overlap and unclassified reporting. Latency is not reported in the code or the evidence summary. Say whether it is deferred.

**Source blockers:** none found. **Unavailable real evidence:** all live scenarios, external CI and approval timestamps, provider receipts, an Authority and an observer. Those remain HOLD and must be recorded as the story's pass-or-hold decision, not as acceptance.
