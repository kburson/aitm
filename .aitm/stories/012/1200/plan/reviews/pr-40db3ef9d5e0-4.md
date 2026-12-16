VERDICT: FAIL

The v2 wire contract is the right #1200 slice: frozen records, independent pin, canonical digest, required `Fact.previous` (no default; JSON `null` only), legacy `aitm.delivery-time/v1` left on its own labels, and same-population Actual + parked + user-only must equal `|W|`. That check is bypassed by the population key, so a certified report can still assert a full delivery and nonzero exclusions together.

**Blocker — delivery partition splits on effort view and cutoff.** `packages/aitm-core/src/aitm_core/metrics/contract.py` (population tuple in `Report.consistent`, immediately after the `if m.basis in parts` branch; equality test in the following `partitions` loop). Spec B defines one Actual per story window: `|W| − |P ∪ U|`, with parked and user-only in that same partition. `population = (m.view, m.subject, m.cutoff_ms)` treats those as separate clocks. `test_partition_never_joins_different_populations_or_cutoffs` locks the hole.

Repro from `pause.json` (`|W| = 6_000_000`: actual `4_200_000`, parked `600_000`, user-only `1_200_000`):

1. Set the report `cutoff_ms` to `6000001`.
2. On the actual measure only, set `view` to `"direct"` and `verified` to `6000000` (or leave view inclusive and set only that measure’s `cutoff_ms` to `6000001` with `verified` `6000000`).
3. `Report.model_validate_json` accepts. Direct (or newer-cutoff) Actual claims the whole window and implicit zero exclusions, while inclusive parked + user-only still certify `1_800_000` ms excluded.

Fix: key Actual, parked, and user-only by story scope only (one cutoff, `view="inclusive"`, `subject is None`). Reject any other view, subject, or second cutoff on those bases. Keep view and subject for effort. Require one verified triple at the report cutoff to sum to `|W|`, and do not leave a second verified exclusion row in the same report.

**Suggestions**

- `decode_record` maps `ValueError` to `Rejected` but not `UnicodeDecodeError` (`codec.py`).
- Gross and closed-gap are global, while Actual is view-scoped. After the fix, keep that one delivery population.
- Interval overlap inside a sum that is under `|W|` belongs to #1201. No child reducers, journal, or estimator work are in this diff.
