## plan

Claude Sonnet 5.5 input SHA256 3b5c30a8709cacf639da2ee988ecee3379aafaf6579bebd5bf9b4692594dd1ea

[06:59:27]
**Verdict: FAIL overall.** I1 and I3 have material blockers. I2, I4 and I5 are ready with small conditions.

**I1 (pins, inventory, capture): FAIL**
1. **Bulk acquisition is hidden in a 3.5h story.** The decisions give M7 an explicit paginated bulk path with Link exhaustion, per-page digests, duplicate refusal, private staging, and two inventory passes with comment-count checks. That path is new code, and no story builds it. It also shifts adapter-boundary work from #525 to M7. Either split it out as an I1b "bulk capture and staging" child (the draft allows up to six) or re-estimate I1. State that no #525 change is needed.
2. **The adapter is qualified only for issue 2171.** Reusing its normalization and literal predicate on list or comments endpoint responses across about 2,165 issues is unproven. I1 needs a fixture-level acceptance check that the adapter's normalization handles the bulk response shapes. Otherwise the capture fails or silently mis-normalizes.
3. **The drift and post-cutoff rule is missing.** State how issues created after the cutoff are treated, and what the pre/post inventory comparison does on a mismatch. The options are block, or record as post-cutoff unqualified.
4. **The independent canonical pin values are not recorded.** These are the wheel digest, source revision, receipt digest and numeric repository ID. I1 cannot verify against pins it was never given.
5. **Rate-limit and bounded-retry behavior is unstated.** Say what happens on a 403 or 429, since any failed page blocks promotion.

**I2 (schemas, fixtures): PASS**
- Condition: name the pinned Core #72 release and schema version or digest as an entry gate. No story currently verifies it.

**I3 (normalization): FAIL**
1. **The "known Timing Log table layouts" are not enumerated.** The "trusted Timing Log formats" decision was required before pickup, and so were the accepted explicit estimate patterns (phase or total, hours, source timestamp). The implementer cannot start without a layout catalog. Supply it, or add an owner-approved catalog as an I2 output and an I3 entry gate.
2. **The attribution and ordering rules are undefined.** "Unambiguous" boundaries, "actor attribution", and "proof of active work" need testable rules, or at least named reason codes, so the fixtures and the quarantine and partial/unknown/disputed dispositions can be written. Only actor IDs are captured, so say what counts as attribution proof.

**I4 (preview, replay): PASS**
- The refusal set and the separate-pin behavior are clear and testable.

**I5 (export, handoff): PASS**
- Clarify which "installed private wheel" is qualified: the new M7 reader or the #525 wheel.
- Say that #523 receives the archive from the owner out of band, since paths and records cannot be published. The receipt should carry only digests.
- Confirm that the single aggregate PR gate means I1–I4 do not merge separately.

**Overall blockers before pickup**
1. Place and size the bulk capture work (I1 split or re-estimate) and prove the adapter on bulk shapes.
2. Provide the Timing Log layout and estimate-pattern catalog and the attribution rules for I3.
3. Record the pin values for the wheel, receipt, repository ID and Core #72, plus the drift and post-cutoff rule.

Cached input 658 new input 8880 output 5653

## plan2

Claude Sonnet 5.5 input SHA256 1c57b99f71efbc3afb4b330289fec1500aaa11939068ae3d953d034196ba2ffd

[07:00:30]
**Overall: FAIL.** One story (I1b) has material blockers. The other stories pass, and the gaps are small enough to fix by amendment.

**I1 (3.5h): PASS.** The pins and the live receipt are explicit and independently checkable. The scope is bounded.

**I1b (4h): FAIL.** Three blockers:
1. **Retained bytes vs. unselected comments.** The decisions require exact response digests, "pinned bytes" for replay, and "never retain unselected comment texts". Raw comment-list pages contain unselected text.
   - State what is persisted. Either keep reduced records plus per-comment ID, count and digest, with raw page digests only as in-memory attestations, or keep the raw pages.
   - Define which of these I4 replays and what the exact page digests prove if the raw pages are discarded.
2. **Post-cutoff creations.** "Refuse… post-cutoff creations" would block capture whenever the live repository gains an issue after the inclusive 12:56:55Z cutoff, and that would also cause drift between the two inventories.
   - Apply the drift comparison to the cutoff-filtered set.
   - Record post-cutoff creations as counted and excluded.
   - Block only on pre-cutoff identity mismatches.
3. **Flagged summary counts vs. blocking discrepancies.** "Flagged ineligible even on agreement" and "any unresolved discrepancy blocks publication" are ambiguous.
   - Say whether an issue with a flagged summary count that agrees across REST and GraphQL is published with a fixed reason code.
   - Say that only a REST/GraphQL ID or count disagreement blocks publication.

**I2 (4h): PASS.** The parsing rules are frozen and unit-explicit, and the positive and negative fixtures are specified. Specify the "authenticated actor alignment" test (which actor ID is compared to which) in the fixtures, so I3 can implement it without guessing.

**I3 (4h): PASS.** The real corpus will probably yield no complete pairs. That is acceptable, because there is no minimum training population and the synthetic positive proof covers the pair logic.

**I4 (3.5h): PASS.** This is conditional on I1b fixing the capture boundary. Replay, drift refusal and separate-pin correction semantics are adequate.

**I5 (3.5h): PASS.** Atomic promotion, clean-checkout replay, the digest-only receipt and out-of-band handoff to #523 are consistent with the privacy decisions.

**Non-blocking:**
- The draft's estimate table (18.5h, five children) is stale. The binding total is 22.5h across six children, so update the table and rank.
- The cutoff is only minutes old, so expect live edits after it. Unqualified handling already covers them.

Cached input 0 new input 31412 output 4291

## plan3

Claude Sonnet 5.5 input SHA256 e3d123d2870c6bbdc4770f439c4140c30ec9f0bee1258d110e4ca9c519ef9268

[07:01:10]
**Overall: PASS.** I found no material blockers.

| Story | Verdict | Blockers |
|---|---|---|
| I1 (intake, 3.5h) | PASS | None. |
| I1b (bulk capture, 4h) | PASS | None. |
| I2 (schemas and fixtures, 4h) | PASS | None. |
| I3 (normalization, 4h) | PASS | None. |
| I4 (replay, 3.5h) | PASS | None. |
| I5 (export and handoff, 3.5h) | PASS | None. |

The pins, privacy boundary, replay scope, and the six-unit plan (22.5h) are consistent after the final capture boundary and binding refinements. The final boundary also settles the earlier conflict over post-cutoff creations: they are counted and excluded, not refused.

One clarification that doesn't block approval: I1's "before and after capture" inventory reconciliation depends on a capture that I1b performs. I1 should deliver the verifiers, pins and first inventory. I1b should run the post-capture reconciliation and the per-issue comment-count checks. This keeps each acceptance criterion with the story that can satisfy it.

Cached input 21307 new input 10648 output 2572
