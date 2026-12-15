## sar 

Claude Sonnet 5.5 input SHA256 974e75b009fdb5e84438b883aaf5a38dcfc799b42878107e1e07905707f6215f 

[20:23:52]
**Overall: FAIL.** There is one code defect in #520, and the evidence for #521 is missing. Hosted and trusted verification are both unverified. I reviewed the diff text only, with no tools.

| Item | Result |
|---|---|
| #519 | PASS |
| #520 | FAIL |
| #521 | FAIL |
| #230 | PASS on content, but it can't be accepted until #521 passes |

**#519 PASS**
- Pins, entry point, disabled-before-enabled registration and `UsageObservation` v1 class identity match the plan.
- The package has no monitor, no session reads and no ingest authority. Only `Direct.submit` calls Core's `ingest_usage`.
- Suggestion: `test_registration.py` doesn't exercise a `requires_core` mismatch or a wrong-version Usage install. The `qualify.sh` pip checks only partly cover this.

**#520 FAIL**
- **Blocker, `cost.py` `reconcile()`:** the inclusive `Totals.picodollars` is `_subtotal(...)` with no range check. Each member is checked for `< 2**53`, but the sum is not. The plan says to refuse overflow. Fix: raise `ValueError` when the inclusive sum is `>= 2**53`, and add a test with two members at about 5e15 each.
- Suggestion: the overlap guard builds `attempts` from `report["turns"]`, so only attempts that have receipts count. An expected attempt with no receipt, listed in two members' rosters, passes. Take the roster from the authenticated coverage or manifest instead, or document the gap.
- Everything else in the review list is covered by tests, except overflow:
  - trusted pins, the known-answer digest `8161c0f…`, and refusals for a wrong pin, project or scope key;
  - the exact-member-set check;
  - retry after a discarded reply, stale CAS, a disabled or absent extension, conflicting provenance, and revised rates as coexisting receipts;
  - privacy markers.

**#521 FAIL**
- **Blocker, no hosted or trusted evidence:** the input has no hosted run result for the composed tree and no trusted base verifier output. The third SHA (`79958ce…`) isn't identified. I can't confirm that the merge candidate and the landed tree equal the reviewed tree. Supply the run URL, the verifier output and the tree-equality check.
- **Blocker, `qualify.sh` doesn't record the source tree:** the plan requires the exact source tree and wheel hashes. The script prints the wheel hashes but not `git rev-parse HEAD^{tree}`. Fix: print the tree hash for the source repo and for private-core.
- **Blocker, installed-wheel proof:** `PYTHONPATH` puts `$core/packages/aitm-core` first, and pytest also runs under Core's own rootdir. If that directory has a flat layout or `pythonpath=src`, the tests may import source instead of the wheels. Fix: before pytest, assert that `aitm_core`, `aitm_usage` and `aitm_agent_cost` `__file__` all resolve under `$out/venv/lib`. Also check that the repo root has no `tests/` package that could shadow Core's `tests.unit.test_c44`.
- Suggestions:
  - `pytest==9.2.0` and `dulwich==0.25.2` are installed without hashes. Hash-pin them.
  - The Usage and Agent Cost wheel hashes are printed but not compared against anything. Compare them against the hosted rebuild.
  - I can't verify the action SHAs or whether `actions/checkout` at `ad86ece…` (with no `repository:` set) is the intended private Core source.
- The Core-only, missing-Usage, Usage-only and both-wheels sequence is correct.

**#230 PASS on content**
- The tests use real Git, the Core ingress and replay, and a discarded reply followed by a reread and an identical retry that leaves one fact.
- Delayed correction and repricing are covered as two coexisting facts, and the original report still reads the same afterward.
- Suggestion: the "timing alone" test supplies a roster but no timing files. Make it assert that duration produces no cost. Name where "complete Actual without usage" is asserted. I assume it is in `test_c44` or the #51 tests, but I can't see it in the diff.
- Record this separately after landing, as the plan says.

**Before re-review:** fix the inclusive overflow, record the tree hash, add the installed-path assertion, and attach the hosted and trusted verification evidence.

Cached input 20453 new input 26911 output 11171 

## sar2 

Claude Sonnet 5.5 input SHA256 65dfef1721f5c3f7d1da066a8aa0a6e94de1d840ca8e38f753ab4992058a9768 

[20:31:10]
**Overall: PASS on source.** No material blockers.

| Story | Result | Basis |
| --- | --- | --- |
| #519 | PASS | The extension is disabled by default and enabled only through host policy. It registers one `UsageObservation` v1 event with no owned paths and no import side effects. The Core range is `>=0.1,<0.2`, Usage is pinned to `==0.1.0`, and wheel-path assertions are in place. |
| #520 | PASS | Pins for window, rate, inputs digest, artifact, report and bundle are checked against reopened and rebuilt evidence. The bundle digest is checked against a fixed known answer. Exact integer picodollars are used with no rounding. Both the per-price conversion and the `Totals` check bound every amount to below 2^53, so overflow raises. The overflow test covers direct and inclusive totals. Inclusive reports require the exact member set, one window and rate set, disjoint sources, and shared-attempt overlap checked against the reopened roster, including missing attempts. Retry, conflict and stale-snapshot cases are tested. |
| #521 | PASS | The script asserts the Core commit and tree and the Core wheel and export hashes. It prints the other wheel hashes, and I accept that recording them plus your local/hosted comparison. The matrix covers Core alone, Agent Cost without Usage (expected failure), Usage alone, and both wheels. Installed module paths are asserted. The workflow actions are pinned by SHA with read-only permissions. The trusted base evidence shows `pass` with head, tested merge and tree consistent with `3159a10…`. |
| #230 | PASS | Tests use real temporary Git planning commits and the real C44 ingress. They cover a discarded reply followed by a re-read and one fact, a stale snapshot giving CONFLICT, and a changed digest giving CONFLICT. They also cover a rate revision keeping two alternatives (381M and 471M), delayed usage keeping both facts with the original unchanged, and a clean tree afterwards. Duration does not price tokens, and the #51 close-history Actual-without-usage cases run in the Core suite. |

**Non-blocking notes:**
- Token subtotals are not range-bounded. They are plain Python integers and don't feed Core quantities, so this is harmless.
- `qualify.sh` doesn't assert the Usage and Agent Cost wheel hashes. They are enforced only by the receipt comparison, which is acceptable.
- The Agent Cost job is a separate workflow (run …721) from the verifier's job set (run …729). XPR should confirm it is required for landing.
- `pytest` and `dulwich` are version-pinned but not hash-pinned. You said this is optional.

Cached input 20453 new input 34872 output 5768 

