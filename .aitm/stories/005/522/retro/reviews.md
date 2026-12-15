## sar

Claude Sonnet 5.5 input SHA256 28c1ab4b557ff6090620ac48c8ebdd3de8d5d873aeccdc3f24e079704ce704b5

[07:09:48]
**Overall: FAIL.** There is one concrete data defect (I3) and several acceptance gaps. I reviewed the supplied diff statically and ran nothing. The coordinator-supplied live capture, GraphQL census, full counts and clean replay are left to XPR.

**I1 (intake pins): FAIL**
- `intake.handoff` checks the supplied wheel bytes against the pinned hashes, but it only checks the installed `aitm-core` and `aitm-github` version strings. Locally modified installed code with the right version would pass.
- `archive.read`, `replay` and `preview` never call `handoff`. `manifest["dependencies"]` is compared with module constants, so the second reader's dependency claim is vacuous.
- Fix: bind the installed distributions to the pinned wheel digests. For example, verify the installed RECORD or file hashes against the wheel, and run that check in `replay`.
- The success path of `handoff` against the pinned receipt is never tested, because the archive tests monkeypatch it. Add a fixture, or show that evidence at XPR.

**I1b (bulk capture): FAIL**
- The README promises private staging and "resume from unchanged, verified staged pages". `intake.capture` has no code for staging or resuming. It returns an in-memory bundle, and nothing writes the bundle with 0700/0600 modes or loads it for replay. Implement that, or remove the claims and state that the coordinator owns it.
- Otherwise the three-pass inventory, page and Link proofs, ID agreement, duplicate refusal and cutoff filtering look sound and fail closed.

**I2 (schemas and fixtures): FAIL**
- There is no machine-checkable story or manifest schema. `read` verifies the digest and `schema`/`parser` strings, not field names, types or the enumerated coverage and reason values. Add a validator to `read` and a read fixture for #523.
- `test_core.py` never touches `aitm_history`. Nothing shows that imported records, estimates or outcomes map to Core's released `Estimate` or `OutcomeRecorded`. Add a mapping fixture, or record that none exists.

**I3 (normalization): FAIL**
- Concrete bug in `estimates`: `str(Decimal(hours).normalize())` turns `20` into `"2E+1"` and `100` into `"1E+2"`. Format with `format(d.normalize(), "f")`, and add tests for multiples of ten.
- A displayed duration that contradicts `row-sec` gives `unverified-duration`. That reason is not in the `disputed` set, so coverage comes out as partial. The spec says contradictory durations are disputed.
- The synthetic positive fixture has an issue `updated_at` earlier than `closed_at`, which GitHub never produces. The chronology rule (`updated_at < start`) therefore can never pass on real closed issues. This is fine for live data, which is all held, but note it in the receipt. I have not marked it as a blocker.

**I4 (replay and refusal): PASS**
- Pin, drift, tamper and destination refusals work, and there is no destructive replacement. `compare` handles added, missing, changed and unknown-coverage cases.
- Non-blocking: the README says staged data is retained after an interruption, but `TemporaryDirectory` deletes it on exceptions. The code also does not fsync the parent directory after the rename.

**I5 (publish, CI, handoff): FAIL**
- Replay does not verify the installed dependencies; see I1.
- The trailing allowlist hunk (`"site": [...archive.py, _load/publish, filesystem...]`) has no file header, so I can't tell which file it edits. It also lists no entry for `_location`, which does `stat`, `is_dir` and `is_symlink`. Supply the full hunk and confirm it covers every filesystem site.
- CI prints the sha256 of the history wheel but does not pin or record it. It also never runs `ruff`. Record the history wheel digest in the receipt or PR.
- The summary receipt exposes only counts, fixed reason codes and digests. I found no leak of titles, actors or paths.

**Re-review after fixes:** the I3 Decimal fix and tests, the installed-distribution binding in `replay`, the schema validation in `read`, the staging claims, and the allowlist hunk.

Cached input 19514 new input 33159 output 20761

## sar2

Claude Sonnet 5.5 input SHA256 808c15153334e0ce378ea284d9bc45c5329886461c35f107fff821ab85ff7038

[07:14:03]
**Verdict: FAIL.** There is one material blocker, in I1b. The other five stories pass.

| Story | Result |
|---|---|
| I1 | PASS. The positive handoff path is exercised only at XPR, where the receipt and wheel hashes are to be supplied. |
| I1b | **FAIL** (see below) |
| I2 | PASS |
| I3 | PASS |
| I4 | PASS |
| I5 | PASS, subject to the XPR items: clean-checkout replay, CI and wheel qualification. |

**I1b blocker: drift handling isn't limited to the cutoff-filtered population.** The binding refinement says to apply drift comparison to the cutoff-filtered population, then count and exclude later creations.
- **`capture` compares mutable fields on every listing row.** It checks `updated_at` and `comments` on all rows against `before`, including PRs and post-cutoff rows, before it skips them. A PR touched mid-scan therefore aborts the capture.
- **A later creation aborts it too.** A post-cutoff issue created between the `before` inventory and the listing makes `require(offset < len(before))` or `require(offset == len(before))` fail.
- **`_validate` has the same dependency.** Its page-count and slicing logic is tied to `len(before)`, so it cannot accept a listing that contains later rows.
- **`_inventory` equality has the same problem.** It compares `updated_at` and `comments` for PRs inside the cutoff, so a PR change between the two inventories blocks promotion.
- **The test doesn't cover it.** `test_cutoff_and_inaccessible` adds the later issue only to the `after` inventory, never to the listing the capture reads.

Required fix:
- Compare id, number, created_at and pr for all rows.
- Compare `updated_at` and `comments` only for in-scope, non-PR issues.
- Tolerate and count trailing post-cutoff rows absent from `before`, and derive page expectations from the listing proofs.
- Add tests for a later creation present only in the listing, and for a PR whose `updated_at` changes.

**Non-blocking notes**
- The README says the positive fixture "models an earlier independently proved revision". `Attestation` binds only the current issue digest, and the chronology check uses the current `updated_at` on a closed issue, which a real GitHub issue can't produce. Reword the README or bind a separate estimate revision.
- `Story` forbids `eligible=True`, so the synthetic positive record never round-trips through the schema or archive. Document this, or add a fixture-only variant.
- `capture` doesn't call `installed()`. Replay does catch a tampered adapter, but gating capture would match the "every read" intent.
- The GraphQL repository ID and exhaustion flag live only in the README's coordinator duty. Recording them in `cross` would make them replay-verifiable.

Cached input 21307 new input 35145 output 22128

## sar3

Claude Sonnet 5.5 input SHA256 edea3f1a34ff1cbde58eee718c8504b8eb6e7205008b845340ae8a2dc353dc50

[07:18:48]
**Overall: FAIL.** One material blocker in I1b. I1, I2, I3, I4 and I5 pass on the supplied evidence.

This was reviewed from the diff only. Nothing was run, and the live receipt was not checked.

**I1 (intake pins): PASS**
- Core, adapter, receipt, source and tree pins are present in `intake.py`.
- CI rebuilds both wheels from the pinned sources and verifies their SHA-256 values and the locked requirements hash.
- `installed()` checks the payload hashes of the installed packages.
- For XPR: `handoff` is only tested negatively in CI, and `archive` tests monkeypatch it. Confirm the positive receipt verification against the original sanitized receipt in the clean installed replay.

**I1b (bulk capture, listing and drift): FAIL**
- **Blocker:** `intake.record` adds `after_cutoff` to the adapter's `meta` and only then computes `digest(meta)`.
  - The retained record digest and `reference().revision` therefore no longer equal the #525 acquired-record digest for the same item. The design requires "update timestamp plus acquired-record digest from #525".
  - No test compares bulk output to the adapter's own output. The spec lists bulk fixture parity as an I1b requirement, and these tests only check self-consistency through `_check_record`.
  - **Fix:** keep the adapter's `meta` and digest unmodified and store `after_cutoff` outside the digested meta. Alternatively, retain both digests and document the M7 digest as derived. Add a parity test that runs the same raw issue and Timing Log comment fixtures through the adapter's normalizer and asserts equal meta and digest.
- **Passing:**
  - The three-way ordered inventory comparison is scoped to the cutoff population, with PRs reduced to four fields.
  - Identity stability, page and Link proofs, and refusal of duplicate or missing pages all hold.
  - REST and GraphQL ids and totals must agree. The summary-count mismatch is flagged as ineligible `summary-count-drift` without blocking, which matches the refinement.
- **Non-blocking:**
  - Drift compares the summary to the cutoff-filtered id count. Using `len(ids)+excluded` would stop legitimate post-cutoff comments from being labeled drift.
  - The validator ignores unknown keys in the proof, part, identity and PR-row dicts. The pin protects replay, but a closed-world schema would enforce "no unselected text" mechanically.

**I2 (schemas and fixtures): PASS**
- Strict v1 Story, Counts, Summary and Manifest models are in place, with canonical digests and a Core v0 and contract fixture.
- The schema forces live rows ineligible, which matches the decision. A later approval source would need a v2 schema.

**I3 (normalization): PASS**
- The parser follows the frozen rules: whole-line hour estimates only, a single known table layout, and exact row seconds.
- Duration, ordering, overlap and competing-log conflicts land in disputed, and partial rows stay null.
- The synthetic positive pair requires matching actor, digest, phase and attempt, and a published estimate with an earlier revision timestamp. Live data has no authority, so every live row is held.

**I4 (replay, preview and refusal): PASS**
- Pin, drift, interruption and conflicting-destination refusals are tested.
- Identical replay reconciles, nothing is replaced destructively, and `compare` reports added, changed, missing or unknown.

**I5 (export, reader, receipt, CI): PASS**
- Publication is digest-addressed and atomic, with fsync and readback.
- The reader checks canonical bytes, schema, digests and installed packages.
- The receipt carries only digests, counts and fixed reason codes.
- Still needed in XPR: live counts, the second clean installed replay, and a pass of the external-call policy check, since the policy hunk shown is partial.

**Required before PASS:** fix and test the I1b digest and parity item. No other blockers.

Cached input 21307 new input 35984 output 31587

## sar4

Claude Sonnet 5.5 input SHA256 2112ce47db6fc00eec3644b1da4fa25cd1639f147b51be9d474045c15014ec3f

[07:22:11]
**Verdict: PASS.** I found no material acceptance blockers.

**Prior SAR3 digest-mismatch finding: refuted.**
- `intake.record` takes the adapter `_record` metadata and sets `after_cutoff` before it computes `digest(meta)`. That is the same order as the pinned reader.
- `test_bulk_parity_with_pinned_reader` runs the installed `Reader.collect` against `record()` for both original and post-cutoff-updated rows. It asserts equal metadata (including `after_cutoff`), equal digest and equal exact body bytes.
- The `Reader._step.select` excerpt wasn't in the material I received. My conclusion rests on that parity test, which exercises the real adapter.

**Blank duration disposition: acceptable.**
- `_duration("")` returns 0 and is only compared against exact row seconds. A blank display therefore agrees only with zero seconds.
- Blank against a nonzero value, or an unparsable display, still gives `unverified-duration` and `disputed`. Both cases are tested.

| Story | Verdict | Blockers |
| --- | --- | --- |
| I1 | PASS | None. Positive `handoff` is only monkeypatched in CI, which the brief assigns to XPR. |
| I1b | PASS | None. REST and GraphQL ID/count agreement, before/after drift, cutoff filtering, Link exhaustion and the summary-count-drift hold are enforced and tested. |
| I2 | PASS | None. The strict v1 schema deliberately cannot represent an eligible record, which matches the all-held decision. |
| I3 | PASS | None. Live import has no authority, so every row is held. The positive fixture requires matching issue and comment digests, actor, phase and attempt, and a strictly earlier published estimate. |
| I4 | PASS | None. Replay requires the capture pin and the manifest pin. The destination is digest-addressed and non-destructive, and an incomplete destination is refused. |
| I5 | PASS, conditional | CI, wheel and clean-checkout qualification, the second installed replay and the live counts are XPR items, not defects in this candidate. |

**Non-blocking recommendations:**
1. Add a test for issue-listing pagination. Only comment pagination has more than one page in tests, and a 2,165-issue run needs about 22 listing pages. The code fails closed, so the risk is availability, not correctness.
2. Compile the `\d` patterns in `ESTIMATE`, `SECONDS` and `_duration` with `re.ASCII`. Unicode digits are currently accepted, but every live row is held anyway.
3. At XPR, check the live `malformed-time` and `unverified-duration` counts. If they are high, the parser's timestamp layout (space-separated) or its zero-display forms may not match the real log format.
4. Directory fsync after rename is absent. The README documents this.

Cached input 21307 new input 36900 output 21151

## xpr

Claude Sonnet 5.5 input SHA256 90e431470af2b4679dd793d852d752ce449a4fae967056c8f6856b064efc8316

[08:13:21]
**Overall: PASS.** I found no material blockers. I reviewed the supplied material only and ran nothing.

**Binding evidence**
- Head `a844d106…`, base `4c348686…`, run 49549472036 attempt 1 and all six job IDs match between the verifier record and the hosted rollup.
- Every hosted check is green. The only skips are the publish, Pages and published-wheel jobs, which a PR run should skip.
- The history wheel hash `9344ae14…` is identical in the local clean build and the hosted run. The replay output reproduces manifest `4d019e86…` and the pinned #72, #525 and receipt hashes.
- Coverage is 22,743 of 23,918 product statements (95.1%) and 1,330 of 1,412 helper statements (94.2%). The coverage-floor job passed.
- The counts reconcile with each other:
  - 1,709 issues equal 1,709 held records, with no eligible records.
  - Coverage splits 1,045 disputed, 292 partial and 372 unknown, which sum to 1,709.
  - 1,709 issues less 1,330 with `missing-estimate` leaves 379 with an estimate, which fits the 386 parsed estimate lines.
  - The 1,829 selected comments fit the 65 missing-log and 160 competing-log counts.
- Only digests, counts and fixed reason codes appear in the PR text and `validation.json`.

| Story | Verdict | Blockers |
|---|---|---|
| I1 | PASS | None. The installed-payload hash binding is in place, and the positive handoff is shown by the `Verified {…}` replay output. |
| I1b | PASS | None. Drift comparison is scoped to the cutoff population. The `after_cutoff` digest parity test and the REST/GraphQL ID agreement hold. The 9 summary-count drifts stay held. |
| I2 | PASS | None. Strict v1 models have forbidden extras and a closed reason enum, and the schema deliberately cannot represent an eligible record. |
| I3 | PASS | None. The frozen grammar and the zero-display rule are tested, and Decimal formatting is fixed for 20 and 100. All live rows are held for lack of independent authority. |
| I4 | PASS | None. Pin, drift, tamper and incomplete-destination refusals work, and replay is non-destructive. `compare` reports added, changed, missing and unknown. |
| I5 | PASS | None. Publish is atomic with fsync and readback. A separate clean-export replay reproduced the manifest, and the hosted job passed 42 tests. |

**Non-blocking notes**
1. The PR text gives the clean-export tree as `b104ece…`, but the verifier's `reviewed_tree` is `b4cc8634…`, with `tested` `1b7325b7…`. That is consistent if `b4cc…` is the merge-with-base tree. Say so in the landing note.
2. `verified_at` (13:24:42Z) precedes the Core CI jobs that finished later, up to 14:11Z. The rollup shows them green now, so this is only an ordering observation.
3. No coverage figure is isolated for `aitm-history`. The floor job passed.
4. 622 stories carry an `overlap` flag (36% of the 1,709), and `malformed-time` and `unverified-duration` are also high. This suggests the parser is strict on minute-resolution rows. It is harmless while everything is held, but M8 should treat these reasons as parser-limited rather than as evidence of bad data.
5. The GraphQL repository ID and exhaustion flag are recorded only as a coordinator duty, not in `cross`. Replay can't verify them.
6. The `\d` patterns accept Unicode digits, and the parent directory is not fsynced after the rename.

Cached input 21307 new input 47045 output 8682
