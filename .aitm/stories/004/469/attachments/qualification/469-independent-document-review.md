# Story #469 independent document acceptance

December 7, 2026. The reviewers worked in separate provider CLI sessions from the Codex author. They assessed a digest-identified document packet against story acceptance, the stated source baseline and selected baseline excerpts. The author recomputed the saved file digests and matched them to the returned verdicts.

| Document | SHA-256 | Independent disposition |
| --- | --- | --- |
| [Design](../../design/2026-12-07-claude-review-pricing.md) | `3e410e1ed99eaf679b1c741760398cb78dfbaa62d0b902ab461ff2dbeaa04833` | PASS, Claude Sonnet 5.5 and Grok 4.7 |
| [Plan](../../plan/2026-12-07-claude-review-pricing-plan.md) | `1fdbee9b3645da442c1912dffdee18593b1eef10552c36478cc6866959feed0a` | PASS, Claude Sonnet 5.5 on revised exact bytes |

Claude Sonnet 5.5 first returned a plan hold for circular qualification ordering, reliance on old receipts for positive route proof, and absent source-extract binding checks. The revised plan puts the controlled sample after the green capture checks, uses old receipts as counter and negative-path references, and requires digest and field comparison of the packaged price extract. The independent re-review accepted those changes. Grok's plan verdict covers the prior plan digest. Its design verdict covers the accepted design bytes.

The registered `peer-review` 0.4.2 primary registration check failed with `APR_PRIMARY_AUTHORITY_UNAVAILABLE`. The dry-run returned `Worktree inventory exceeds its bound` for 256 worktrees against a 128-worktree limit, with no entries offered for pruning by Git's dry-run. This story used separate provider CLI reviews, as in [#1054](https://github.com/kburson/aitm/pull/1054). This record contains independent document dispositions. Registered protocol activation and lifecycle status were untouched.

Baseline trunk `dfcd76c49f27e9945c3d93980ad6da0db5facfa3` passed 359 focused Usage tests using the locked Usage project environment. The archived #461 Sol report reopened through both CLI formats and rebuilt to the stored bytes, SHA-256 `5aa9e19e38a94db902f0ff7f8ffee9b277230c49a7560ffa6a836cfdbed81649`. The vendored Core receiver matched the #459 fixture SHA-256 `eb1da4e1441bdad0d436b9282d5b67e1e6b3dad8e3215e77443de5e211b91c74`. These are baseline checks. The controlled Claude sample and mixed-provider candidate checks are implementation deliverables.

## Independent verdict excerpts

Claude Sonnet 5.5, first review.

| Document | SHA-256 | Verdict |
| --- | --- | --- |
| Design `2026-12-07-claude-review-pricing.md` | `3e410e1ed99eaf679b1c741760398cb78dfbaa62d0b902ab461ff2dbeaa04833` | **PASS** |
| Plan `2026-12-07-claude-review-pricing-plan.md` | `71f5680ac9f64db244d44252c97c6172ae9b9ab176727c3cf2ca92e0f1f334a5` | **FAIL** (three narrow, mechanical blockers) |
## Design: PASS

Grok 4.7, prior plan revision.

Both documents pass. I would accept them to guide implementation.

**Design: PASS.** `3e410e1ed99eaf679b1c741760398cb78dfbaa62d0b902ab461ff2dbeaa04833`
**Plan: PASS.** `71f5680ac9f64db244d44252c97c6172ae9b9ab176727c3cf2ca92e0f1f334a5`

## Claude Sonnet 5.5 final plan review

### Re-review: Story #469 implementation plan

**Plan digest:** `1fdbee9b3645da442c1912dffdee18593b1eef10552c36478cc6866959feed0a`
**Design digest (byte-identical to the one I accepted):** `3e410e1ed99eaf679b1c741760398cb78dfbaa62d0b902ab461ff2dbeaa04833`

I did not recompute either digest (no tools). I cite them as supplied.

## Verdict: PASS

I would accept this plan to guide implementation. I found no remaining blocker.

## Prior blockers

1. **Circular live-capture ordering is resolved.** The live review is now the fourth Task 1 bullet. It comes after the failing tests, the implementation and the green run. Its sanitized sample is explicitly preserved for Task 3.
2. **The preamble contradiction is resolved.** Existing Claude receipts are now only "counter and negative-path references". Positive route qualification must come from the controlled review.
3. **The source-extract binding is resolved.** Task 2 adds failing tests for a wrong extract digest and for provider/model/tier/region/date/rate mismatches. It also adds a qualification gate that does a byte and field comparison of the packaged extract against the Claude card: SHA-256, URL, dates, identity fields and all five rates.

## Earlier should-fix items, all addressed

- **Loader tests.** They now cover misordered dates, noncanonical bytes, missing cards, wrong fixed identity fields, Sol parity from v2, and v1 yielding no Claude rate member.
- **Auth probe.** The matrix covers timeout, failure, oversized or malformed output, logged-out and non-first-party results, unreadable settings, and an assertion that raw auth output and environment values are never stored. Preflight must use the same executable, working directory, filtered environment and settings as launch.
- **Legacy receipts.** `receipt.get("rate_route")` is used. The v1 bundle keeps the `unsupported-rate-model` gap, so the #461 rebuild stays byte-stable.
- **V2 validator.** It requires exact Claude Opus, a bounded parent print turn and nonempty request inputs. The `aitm.session-turn/v2` schema string is named.
- **Thinking tokens.** Receipt-level thinking requires every request row to carry it and its sum to reconcile. Each request's thinking is bounded by that request's output.
- **Terminal snapshots.** Only final retained snapshots with a native stop reason can support pricing. This is consistent with the design's interrupted-work rule, because an interrupted turn whose retained requests are all terminal can still contribute a subtotal.
- **Positive control.** A fully reconciled Sol+Opus-only case is added, and it checks that the existing verification gate still governs Cost.
- **Arithmetic.** The 10/20/30/40/50 fixture states gross input 30 and gives 40 + 4 + 150 + 320 + 1000 = 1514, so exactly `0.001514` USD. That matches the design's rates.

## Residual delivery verification (not document blockers)

- **Replay of a marked revision by an unmarked observation.** The plan and design both say marked revisions require an exact replay match. If a proof-less recovery replay then raises a conflict, check that this fails closed and leaves stored evidence intact. This is a behavior check, not a gap in the text.
- **Live qualification evidence.**
  - Positive 1-hour writes appear in the native sample.
  - The preflight/launch/attempt binding is recorded.
  - The 5-minute path is claimed live only if it is observed.
  - The sample is sanitized before it is committed.
- **Source extract content.**
  - Effective date 2026-11-09 and observation date 2026-12-07.
  - The rates and the PDF URL.
  - The effective date is not independently confirmed by the supplied baseline.
- **#461 reopen.**
  - Report ID `0feeb147…c40e`, artifact commit `52e57ed3…6f2e` and envelope `5aa9e19e…1649` must match.
  - Both CLI views must also match.
- **Receiver and Core export.**
  - The receiver hash `eb1da4e1…1c74` must match.
  - Core export projection and fixture acceptance of Claude rows must hold.
  - The `rate_basis` string must change correctly on a rate-only revision.
- **Trunk seams.** Revalidate `dfcd76c4…facfa3` at pickup. In particular, confirm `_MODELS` and `_ROUTES` already admit `claude-opus-5-5` on the print surface, and confirm the `_ingest` and replay semantics assumed here.
- **Closeout.** The CI, trusted-verifier, integration-cap and coverage-floor results, the independent source review of the exact revision, and the Agent Cost record.
