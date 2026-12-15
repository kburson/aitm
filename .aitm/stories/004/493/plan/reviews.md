## plan 

Claude Sonnet 5.5 input SHA256 d25c60acb84260b0adde7dba8223a5568a25d14beeb45e0a3bbb64d642820b85 

[20:17:30]
**Overall: FAIL.** The sequencing is sound (#519, then #520, then #521, then #230, with #51 and #459 closed). The blockers are in #520's design and in one scope conflict in #521.

## #519 — PASS, with conditions
- Register Core's own `UsageObservation` class. `ingest_usage` matches `event.model is UsageObservation`, so a package-local copy or subclass would return UNAVAILABLE. Add a test for this.
- Set the dependency ranges explicitly. Use `aitm-usage` at an exact or `~=0.1.0` pin and `aitm-core>=0.1,<0.2`. Add a test that the manifest version equals the wheel metadata version, because that value goes into `UsageProvenance.extension_version`.
- `ingest_usage` refuses any operation owned by an extension (`context.owner.extension is not None`). State in the design that the package only builds observations and registers the contract. Core-owned callers do the ingest.
- Test disabled and absent registration as UNAVAILABLE with no append. Test that importing the package never self-enables it.
- Cite the #72 digest value and the expected result when you rebuild from `ad86ece8`. "Check its published digest" is not a checkable gate until the literal digest is written down.

## #520 — FAIL
1. **Caller approvals are not enforced.** `build_core_export` takes the window and `rate_sha256` from the report's own manifest and checks the rate card only against that value. The plan says the caller approves roster, timing, window and rates. Add explicit equality checks of the window, `scope_authority`/attempt roster and `rates.sha256` against caller-supplied values before building. Otherwise the report authenticates itself.
2. **The expected digest could be circular.** If tests compute the expected SHA with the same `render_core_bundle` call, they prove nothing. Specify an independent source, such as a committed fixture digest or a separately produced one. Test that a wrong digest, a wrong scope key (the HMAC refs change the bundle) and a wrong artifact commit all refuse.
3. **"Alternatives, never additive" can't be enforced by the observation as written.** `UsageObservation` has no revision, supersession or group field, and receipts are keyed on `(producer, receipt_id)`. Two report IDs for the same scope are two facts. Core's reducer may sum them. A reused receipt_id with different data returns CONFLICT, so a revision would be refused. Before implementation, settle with the #51 and #72 receiver contract how revisions are represented and read. If Core can't express it, define a qualification rule that holds the later snapshot as unknown or refuses it, and test it.
4. **The recorded subtotal's source is ambiguous.** The report-level `api_estimate_usd` may include rows that are not compatible. Provenance rows carry `row_sha256` but no amount. Define the quantity as the sum of `price.usd` over the compatible wire rows only, cross-checked against the report. State the availability mapping: complete maps to estimated, any held or pending maps to partial or unknown, and never observed.
5. **The precision rule needs a bound.** USD with at most 12 decimals converts exactly to integer picodollars. Refuse or hold anything with more digits or beyond `Count`'s bound. Never round.
6. **`source_digest` is a single digest, but three things must be referenced** (report, price, wire). Specify the digest construction, for example a canonical digest of the three hashes, with `proof_refs` as IDs or hashes. Never put local paths, the scope key or raw identifiers in them. Add privacy tests that scan the observation and refs for these.
7. **The dependency on `aitm-usage` is on private modules** (`..types`, `.pinned_*`, `.store`). Either require a public entry point or pin exactly. Add an import-surface test against the pinned wheel.
8. **Inclusive reports:** define the disjointness oracle. It should be the (source HMAC, revision) pairs in provenance rows, with one shared scope key, project, window and rates. Test a missing member, an extra member and overlapping evidence, each holding as unknown.
9. **Retry and ambiguous acceptance:** the tests must assert that a stale pin gives a CAS conflict and then a reread. They must also assert that a prior identical fact gives COMPLETED, and that the same report ID with different bytes gives CONFLICT.

## #521 — FAIL (small)
- **Scope conflict.** The story text says #521 "own[s] the separate authorized publication", but the brief says no package publication. Amend the story text to make publication out of scope.
- **Name the matrix.** "Both optional wheels" is ambiguous. I assume it means `aitm-usage` and `aitm-agent-cost`. The cases to run are:
  - Core alone.
  - Core plus usage.
  - Core plus usage plus cost.
  - `aitm-agent-cost` without `aitm-usage`, which must fail dependency resolution.
- Specify the wheelhouse for the offline build, including how third-party dependencies are pinned, and record wheel and source-tree hashes.
- Say how the composed tree is checked: the same hosted and trusted base checks, run on the final merge-candidate tree, not on child commits alone.

## #230 — PASS, with conditions
- Make the "disposable pinned planning evidence" reproducible, and assert that no backlog write targets a real repo.
- The "ambiguous acceptance" test must discard the reply, reread at a fresh pin, then retry. Assert exactly one retained fact.
- Add an explicit case that tool duration alone adds no cost, and one that Actual can qualify without usage. Both are in the story's acceptance criteria and missing from the brief.

Cached input 0 new input 37738 output 6114 

## refined 

Claude Sonnet 5.5 input SHA256 cd05bc93009e3f8981e21306f8ba94336491714a38b1492f114e36088b35efae 

[20:18:19]
**Overall: PASS.** I found no material blocker in the amended plan. Two items must be settled in JIT before the stories that own them start.

**#519: PASS**
- The version bounds, metadata check, host class identity and disabled-policy test are enough.
- The boundary is clear: Core callers alone invoke `ingest_usage`, and the package has no monitor, raw session reads or lifecycle authority.

**#520: PASS, with one condition**
- Before coding, confirm that `build_core_export` and the #459 canonical manifest code are provided by the declared dependencies (aitm-usage 0.1.0 and Core >=0.1,<0.2). If they aren't, the dependency metadata is incomplete and the installed-wheel test would fail.
- Say explicitly that the package alone sums wire rows (within one report, and across members for inclusive reports). The Core reducer only stores a dictionary indexed by producer and receipt and never sums.
- The 3.5 h estimate is tight for this scope. That is a schedule risk, not a blocker.

**#521: PASS, with one condition**
- "Landed tree must equal reviewed tree" needs a rule for trunk moving after base d3789a0. If trunk advances, the merge commit's tree will differ, so the PR must be rebased or requalified and re-reviewed before merge.
- The test matrix is complete.
- The story body still says it owns publication. The amended plan, where publication is conditional and deferred, must take precedence.

**#230: PASS**
- Fixtures, `MemoryBackend`, disposable Git, discarded-reply replay, "no cost from duration" and "Actual without usage" are all covered.
- The no-backlog-writes rule is correct.
- The story's acceptance text still says "live" qualification and names the C44 receiver. Align it to the disposable-evidence approach.

I couldn't check the digests, hashes or #72 availability without tools. Those remain gates at execution.

Cached input 20453 new input 12254 output 2981 

