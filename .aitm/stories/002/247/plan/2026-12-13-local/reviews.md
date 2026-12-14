# Independent Claude Sonnet 5.5 planning reviews

## plan

[22:03:15]
**#249 V01: FAIL**
- **Rollup handling contradicts the design.** The plan says to "reject included rollups if ancestry is uncertain, malformed or restricted." The design says to withhold inclusive values that include excluded descendants and give them a controlled *Scope excluded* reason. Rejecting could fail the whole build, or drop #139's inclusive rows without a reason. Decide this explicitly: malformed or uncertain ancestry fails closed, while restricted descendants are withheld with *Scope excluded*.
- **Historical replay is unproven.** The plan adds a reader at `bc8063b…` and retained hashes that the design doesn't name. Cite where the retained snapshot and validation hashes live. State that the reader's reviewed revision is pinned and that the tests fail if a hash is absent.
- **Two design checks are missing.**
  - Name the build inputs: `builder_sha` and an injected build UTC for deterministic replay.
  - Assert the exact verification stamp, 2026-11-12T00:17:47.654Z, for Actual and working wall time only.

**#248 V02: PASS**, conditional on V01 landing and owner sequencing.
- **Landing gate.** Gate on the *landed, verified* V01, not on acceptance alone. The re-pin and API recheck cover this.
- **Design coverage.** The plan matches the design on the channel and lock model, the equal-pin rule, historical replay kept outside the live channel, and `make dashboard` left untouched.
- **Items that rest on the design's "full acceptance criteria apply."** Name them in the pickup so the reviewer checks them:
  - the primary reason on every Unknown summary row;
  - Partial values labeled as recorded subtotals;
  - direct and inclusive scopes inspectable;
  - the #139 before/after clean-checkout render, with no inferred Cost or wait;
  - the README approval boundary and digest-verification steps.

Cached input 20453, new input 10681, output 4265.

## plan2

[22:03:52]
**#249 V01: PASS**
- The rollup conflict is resolved. Malformed or uncertain ancestry fails closed. Restricted rollup rows are kept, with value, evidence and verification withheld and a controlled *Scope excluded* reason.
- Historical replay is anchored to a reviewed `bc8063b…` reader, retained hashes in the intake table, and a failure if a trusted hash is missing.
- `builder_sha`, the injected build UTC, and the exact 2026-11-12T00:17:47.654Z stamp for Actual and working wall are now explicit.
- The operator-record binding and reason, #209 and watermark checks are covered.

**#248 V02: PASS**, conditional on #249 being landed and verified, then re-pinned. All five items I flagged earlier are now named. One minor gap: the synthetic-profile render is not listed. It is not a blocker.

Cached input 20453, new input 11585, output 1405.

## local

[22:04:35]
**FAIL**

Blockers:

1. **Unconfirmed prerequisites.** The plan hinges on "confirm supported consumer surface" (ReadEvidence, IndexRow schema, index v1, exact-tree fallback). Nothing in the plan establishes these as released or supported. Required evidence: the owner's M6/#72 acceptance and the Core support statement. Without them, the plan has no pickup gate.
2. **Scope vs. estimate.** 3.75h covers the wheel pin, schema-to-TS generation with a clean-regeneration test, the admission checks, projection, a hardened loopback server, an extension/CLI, deterministic prebuilt assets, Node-free install, CI, and independent review. That is not credible and should be split.
3. **Ownership conflict.** The plan claims the lock, CI and workspace metadata, but also defers them to "separate review if necessary." That leaves the owner of the CI admission gate undefined.
4. **Unresolved visibility rules.** The plan's "approved numeric story IDs" and "visible edges" depend on the hosted-coverage design, which wasn't provided to me. Leak tests can't be specified without it.
5. **Stale pins.** The trunk SHA and wheel digest need re-verification at pickup, and the plan gives no concrete procedure.

I had no tool access, so I couldn't verify any of this.

Cached input 20453, new input 7001, output 461.

## local2

[22:09:33]
**Aggregate order:** C18/#23 → V03a → V03c → V03b → V04 → V05–V08 → V09. V01→V02 is a prerequisite of V05.

| Plan | Verdict | Material blockers |
|---|---|---|
| #23 C18 | **PASS** | None for source. The gate is a verified trunk landing, with #555 reconciled before V03a pickup. |
| V03a | **FAIL** | The approved ID and display-name scope has no pinned artifact (path, digest, owner approval), so leak tests can't be specified. The plan says #555 stays draft but also treats it as part of the #72 wheel. Cite the leaf that delivers the IndexRow and ReadEvidence schemas, because C18 lists none. "Optional typed fields for V05–08" is unscoped inside 3.5 h. |
| V03b | **FAIL** | It packages prebuilt assets that V03c generates, yet it runs before V03c. Reorder to V03a → V03c → V03b, or define a committed stub shell. |
| V03c | **FAIL** | CI must install the private wheel, but the plan gives no access route. Nothing may be distributed or uploaded, and no secret or runner source is named. It says "no root change" while a CI workflow edit is required. Name the CI owner and the wheel-provisioning path. |
| V04 | **PASS** | Gated on V03. It must freeze the shared interface (view model and module hooks) at its acceptance, before V05–08 start. |
| V05 | **FAIL** | V02 is accepted only conditional on V01, and V01's acceptance is unevidenced. The aggregate would also pull `tools/story_dashboard` work into a viewer PR. Settle V01/V02 first, or drop the dependency through a reviewed scope change. |
| V06 | **FAIL** | Nothing shows #72 exports admitted workflow events with visibility rules. Only the 185 index rows and the Discuss invocation are evidenced. Return it to planning. |
| V07 | **FAIL** | There is no evidence of approved summaries, document references or outcome exports, and no approval source. |
| V08 | **PASS** | Backed by the verified exact suggested invocation. Gated on V04 and the frozen interface. |
| V09 | **FAIL** | The tutorial and docs overlap V13, which is deferred. "Rollback" is undefined without a deployment. It has the same private-wheel CI access gap as V03c. |

I could not verify any of this: the review ran without tools, and the #72 evidence, #555 status and trunk SHA come only from the plan text.

Cached input 20453, new input 20098, output 4479.

## local3

[22:10:57]
**Regrade (design review only, no tools; evidence is taken as stated and checked at integration)**

| Plan | Verdict |
|---|---|
| C18/#23 | **PASS** |
| V01 #249 | **PASS** |
| V02 #248 | **PASS** (needs V01 landed and verified, then re-pinned) |
| V03a | **PASS** |
| V03c | **PASS** |
| V03b | **PASS** |
| V04 | **PASS** |
| V05 | **PASS** |
| V06 | **PASS** |
| V07 | **PASS** |
| V08 | **PASS** |
| V09 | **PASS** |

**Unresolved material blockers: none.**

The binding decisions close the earlier blockers:
- Per-invocation `--approve ID=NAME` replaces the missing approval artifact.
- The schema hashes are now pinned.
- The order V03a → V03c → V03b removes the asset dependency.
- The CI route is named: an ephemeral checkout at `ad86ece`, a wheel built per `docs/release/core-m1.md`, a pinned hash, and no upload.
- V06 and V07 now have explicit evidence paths.
- Rollback is dropped.

Integration checks, not blockers:
1. **V06:** confirm that `Repository.read_blobs` and the Core envelope validator are public in the #72 wheel. Reuse Core's validator rather than reimplementing it. If either is not public, V06 returns to planning.
2. **V03c/V09:** the offline build in `core-m1.md` needs a populated uv cache, so CI needs a hash-locked priming step. Fail closed on any wheel or requirements digest mismatch.
3. **V09:** treat "rollback" as the V02 pointer-recovery tests only.
4. **V02:** add a synthetic-profile render test.

Cached input 0, new input 42340, output 3131.
