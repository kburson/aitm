[20:32:32]
**Design: FAIL**
**Plan: FAIL**

Both fail because the plan relies on tooling that can't run without a published release. I read the amendment, linked design, intake, C50 prep and the 71 delivery receipt. I also checked the runner source in trunk. I wrote nothing.

**Design blockers**
1. **Contradiction with the linked design.** `design/2026-12-12-72-release.md` is unchanged. It still says "Publish only after explicit owner authorization". It also requires `plan/approval.json` and the `aitm.core-m1-evidence/v1` schema. The amendment lists no sections as superseded. `plan/2026-12-12-72-release.md` still has dispatch, publish and approval gates, and `story.md:114` still says "A separate release authorization is required". The amendment says it replaces "the live distribution portion". It doesn't say which gates are void. The earlier PASS in `reviews/2026-12-12-72-regrade.md` covers the public design, not this one.
2. **No durable owner decision.** The owner's choice is stated in prose only. There is no linked record of the decision, its date or its scope. The intake file still says `"status": "awaiting exact release authority"`. The replacement of the epic gate also has no record.
3. **Unchecked downstream effects.** #72 blocks #228, #229 and #522–525. The amendment doesn't say whether those stories need a published wheel. Closing #72 on a private result could break their assumptions.
4. **Evidence schema is under-specified.** `aitm.core-private-qualification/v1` has no validator and no required result fields. The old design had suite counts, C50 operation count, elapsed time and body hashes. The new list drops them and doesn't define "per-platform reports" or "benchmark". Nothing says how a reviewer rehashes the local-only files against the commit-pinned links.

**Plan blockers**
1. **Step 2 can't run as written.**
   - `test_published_release.py` fails without `--release-manifest`. It stages and verifies a live GitHub release, receipt and tag (`core-checker.md:3`).
   - No release exists. The landed run's publisher job was `skipped` and the manifest has no release ID.
   - The plan names no way to run the C59 suite plus `reference_legacy` against a local wheel. Without one, it needs a new runner mode, which is out of scope and not estimated.
2. **Step 3 has the same gap.** The C50 prep says "published assets" and "verified published wheel". `c50_release_benchmark.py` records `published_operation_ids`. The plan doesn't say what identity check replaces the release checks.
3. **Step 1 doesn't say which wheel gets installed.** "Build offline … compare every wheel byte" could mean the artifact, a local rebuild, or both. A macOS rebuild may not match the Linux CI bytes, and there is no fallback if it doesn't. The old design forbade substituting a rebuilt candidate. The installed wheel should be the downloaded artifact, verified against SHA-256 `83e7037f…ee0df` and manifest digest `0f957fd5…`.
4. **Retries are unbounded.** "Investigate any failures" and "retain failed attempts" don't say whether a rerun can pass or when to stop and hold. Owner-only recovery was dropped, and a flaky suite could be rerun until green.
5. **Hosted evidence is weaker than stated.** Run 49048197654 tested the synthetic commit `1f17997`, not the landed commit. It shares the tree and wheel hash with the landed run, but its harness hash (`205a36…`) is a different tested commit's. The plan says "same suite and harness digests" without saying how that is proven against the landed commit. The `native` count is 39 in that run, and it must be compared per group.
6. **Estimate and clock.** "The existing C60 estimate covers this substitution" is unargued, especially if blocker 1 needs tooling work. The 0.5/1/1 split and the actual-time rules were dropped.

**To reach PASS**
- Amend or supersede the design, release plan, story and intake so there is one consistent private scope.
- Link the owner's decision.
- Define the local-wheel invocation for the C5 and C50 runs, or explicitly scope and estimate the runner change.
- Fix the evidence schema and its validator.
- State the retry and hold rules.
- State the downstream impact on the blocked stories.
