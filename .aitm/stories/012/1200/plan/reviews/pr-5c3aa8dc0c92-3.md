VERDICT: FAIL

A complete Actual is not tied to the cycle window unless parked and user-only are both present and complete. That accepts a verified net delivery when exclusions are missing or partial, which spec B.3 forbids: missing pause or in-flight bounds preclude a complete deduction, and Actual is |W| minus parked and user-only.

**Blocker.** `packages/aitm-core/src/aitm_core/metrics/contract.py`, `Report.consistent` (partition loop, about lines 348–351). The check is only `total > window_ms` or, when all three bases are verified, `total != window_ms`.

Repro 1: load `fixtures/metrics/sequential.json` and set the Actual `verified` to `1` (window 21,600,000). Validation succeeds. Repro 2: `tests/unit/test_metrics_contract.py` `test_partial_exclusion_cannot_complete_or_excuse_a_partition` (about lines 508–516) turns user-only into a partial with `observed` 60,000 and still accepts Actual 4,200,000 plus parked 600,000 on a 6,000,000 ms window.

Fix: for one population (view, subject, cutoff), if Actual is verified, parked and user-only must be verified or truly absent as zeros, and the three must sum to `window_ms`. Any partial sibling in that set must reject a complete Actual. Keep the existing overflow check. Omitted zeros stay valid only when the remainder is zero (`sequential.json`, `zero.json`).

`Fact.previous` is required and has no default. Explicit null is the genesis value. Omitting it fails `decode_record`. That is not a defect.

Goldens for 6 h / 3 h / 1 h, 6.5 concurrency, the 70/10/20 pause, reopen gap, shared-batch unknown children, v1 rejection, and the additive v1 dashboard test match #1200’s examples. Ports, pin checks, and legacy field names are in scope. Reduction, enrollment, and money stay later stories.

**Suggestions.** Do not treat direct and inclusive views as one population without a conservation check. Open `Ref` kinds will not catch a misspelled pickup or ack. Board-hour rounding is prose only, which fits a later projection story.
