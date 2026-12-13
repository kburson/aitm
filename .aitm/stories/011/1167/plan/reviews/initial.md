[08:05:15]
**Design: PASS**

The design matches the evidence. A single fresh `lstat` fires only for a valid owner-only regular journal with zero links, which is the signature captured in all 10 holds. The second result gets full validation. The database, WAL and shm checks stay strict, and the journal is never mutated.

- **Error handling:** "Hold on other filesystem errors" is satisfied on both paths. The `producer_database` loop at `dispatch_ledger.py:171-177` runs inside the `_open` body, so an `OSError` there is rewrapped as `DispatchHold` at lines 128-131. The retro's wording is looser than the code, so the tests should assert `DispatchHold` for both paths.
- **Recheck count:** One recheck is justified by the 10 captured frames, where the name was gone afterwards. The fix is still probabilistic, and the design should say so.

**Plan: FAIL**

- **Wheel gap:** Step 3 says the fix "does not change the already qualified Core wheel". That means the qualified wheel keeps the flake. The plan needs to say whether a rebuilt wheel and requalification (#72-style) is in scope, deferred to a named issue, or accepted as a known limitation. Otherwise the story closes with the defect still shipping.
- **No pass criterion for the stress run:**
  - The baseline was 10 holds in 8,000 trials (8 drivers × 1,000, separate ledgers).
  - The plan should require the same 8×1000 run to produce zero holds. At that base rate, zero holds is meaningful (about e⁻¹⁰ by chance).
  - The recheck-exercised path should also be shown to fire on real runs, not only in synthetic tests. The retro's final process test saw no rechecks, so it proves compatibility only.
- **No Linux check:** The zero-link behavior is APFS-observed and Linux is unverified. The plan relies on CI for this without saying so. It should state that the test is metadata-scripted, so it is platform-independent, and that the real-race validation is macOS-only.

Fixing the first two items would make the plan a PASS.
