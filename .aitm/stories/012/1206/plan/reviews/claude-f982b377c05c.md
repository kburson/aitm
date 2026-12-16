[14:02:42]
VERDICT: PASS

This is a static read of the supplied diff, with no tests run by me. The CI results are the data you gave me, and I checked the unit-test expectations by hand arithmetic.

**Scope fit (#1206 AC and plan)**
- `metrics_invocations.py` binds provider, model, tier, actor, assignment, attempt, source, start/end and watermark.
  - It validates nonnegative integer counts below 2^53, `cached + creation <= gross`, `reasoning <= output` and the total lower bound or equality.
  - `decode` recomputes `new` and re-encodes, so shifted splits, extra fields and duplicate keys are rejected. The `type(tokens) is TokenCounts` check blocks leaked subclass fields.
- `metrics_prices.py` keeps billed, reported and estimated amounts separate and in one currency.
  - Rates are exact `Fraction`s, and money passes one exact picodollar boundary with no rounding.
  - It validates a pinned inventory by digest and cutoff, and keeps estimates, receipts and cards immutable.
  - A correction yields a new card digest without touching the prior `Result`.
  - A missing price card leaves the quantities intact.
- I recomputed the arithmetic and it matches the tests:
  - Codex 100 gross with 40 cached gives 60 new.
  - Claude 90/40/7/3/20 gives new 60 and estimate 0.000256.
  - Grok gives 0.000250.
  - Ten tokens at 2/M gives "0.000020", and 5000 + 5000 overflows 2^53 ticks.
  - Grok 7 ticks give "0.0000000007".
- The 21 and 26 test counts match the catalog additions and the test files. The qualify.sh and README changes are consistent with each other: legacy Core fails closed, and v2 runs against candidate Core with the installed Usage and Cost wheels.

**Python 3.13 and Pydantic 2 semantics (no defect follows)**
- `ModuleNotFoundError.name` is `"aitm_core.metrics"` for the missing submodule, so the guard works.
- Frozen `Receipt` is hashable, so `set(receipts)` works.
- `strict=True` with `revalidate_instances="always"` accepts `Pins.model_validate(instance)`.
- `None in (…, 0)` is correct, because `0 == None` is False.
- `StrEnum` dict-key lookup by string works.
- `_money`'s `rstrip(".")` strips only the trailing dot.
- Slots dataclasses with properties are fine.

I found no blocker.

**Should fix or confirm before #1207 consumes this (non-blocking)**
1. **All-or-nothing integrity failure.** `_inventory` in `metrics_prices.py` raises `ValueError` on any unexpected, conflicting or late row.
   - Example: a byte-different re-export of the same occurrence with a later watermark discards pricing for every other valid occurrence.
   - The spec says to quarantine the conflicting identity and preserve independent valid dimensions.
   - Fix: return per-occurrence quarantine reasons in `Result`.
2. **Provider semantics are unanchored.** The Usage tests hand-build `TokenCounts` from assumptions in code comments.
   - Examples: Claude input includes reads but excludes writes, Grok gross includes creation, and reasoning is inside output.
   - The plan required independent field definitions, and nothing here ties them to adapter fixtures or provider documentation.
   - Grok reasoning-versus-output semantics are the least evidenced. If reasoning is reported separately, `reasoning > output` rejects valid data and estimates undercount.
   - Fix: add adapter-derived fixtures or cited definitions.
3. **No parity with #493.** `_money` and `_estimate` reimplement pricing instead of reusing `cost.py`, so "existing cost ticks" is asserted, not tested.
   - Fix: add a test that compares against the existing calculator on shared inputs.
4. **Missing reason codes.** `Summary` and `Row` do not record why a quantity is absent (no rate, inexact tick, ambiguous charge, overflow).
   - Aggregate overflow returns `unknown` with every expected key listed as missing, hiding the valid observed subtotals.
   - Core `Measure` requires reasons for non-complete values, and #1207 will have to guess.
5. **Checklist ambiguity.** The Dev entry says "two errors and two failures. Three recovered on retry". The fourth is not accounted for, though the hosted full run later passed.

**Optional improvements**
- `_Pinned.digest` hashes `model_dump_json()`, which depends on Pydantic field order and defaults. Use Core's RFC 8785 encoder, and document how hosts compute the digest.
- `reasoning` and `cache_write` quantities are subsets of `output` and `new`. A summing consumer would double count, so label them as included-in-parent.
- Raising `RuntimeError` at import breaks `except ImportError` capability probes. An `ImportError` subclass would be gentler.
- `Card.predecessor` and watermark monotonicity are never checked.
- Rate matching uses only the invocation start time. Boundary-straddling requests are untested.
- The `Summary.verified` field name on `.estimated` and `.reported` is easy to misread as "verified bill".
- There is no explicit test that a subscription receipt stays unallocated, beyond the `occurrence=None` case.
