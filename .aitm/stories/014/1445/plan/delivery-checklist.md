# #1445 · Delivery record

Codex implements and owns closure. Standalone P0 with no prerequisites. Attempt 1 targets trunk 4637c7bc4823aa4efb53e85f288c3e26159f8a97. Ordinary native admission reported no holds, queue or infrastructure issues. See [admission](admission.json) and [baseline](baseline.txt). Use the ordinary authenticated PR gate, signed evidence verifier, Core CI, isolated regression tests and disconnected wheel comparison.

Owner adopted [formal direct review](direct-review.md) for [design](../design/updates.md), [plan](updates.md) and source. Reviewer is separately selected for each session. Grok 4.7 High XPR required on all three. Codex responds. No advisory credit.

Grok 4.7 High [design XPR](../design/reviews/1445-design-xpr-01/reviewer-response-1.md) accepted round 1 with no findings. Core replay and policy validation passed with design declared-manual sha256:1c7f5f157c5640b6dd054fc60bda641b8b5f65c832748105f818bfe81b6d8f80. No native protocol receipt claimed.

Grok 4.7 High [plan XPR](reviews/1445-plan-xpr-01/reviewer-response-1.md) accepted round 1 with no findings. Core replay and policy validation passed with plan declared-manual sha256:e551e166bf0a3c24fced03bc9d4ad309f12689afbc36e738bd3fcc81cd488ccb. No native protocol receipt claimed.

## Candidate 17bd2d0e3dc841df8a728096de2474978027ab92

JIT clarification. The design's bucket label “thousands” is a typo. Each reviewed path is the literal Git path in the signed-off request's observations (012 and 014). No bucket inference or change to the ten bound occurrences. Document acceptances d0209a2fa and 3a57af19a preceded implementation.

[Red unit proof](evidence/red.txt) on 4637c7bc4823aa4efb53e85f288c3e26159f8a97. All ten positives and the duplicate control failed as expected before the fix. The final mapping file passed 24 tests, the locked Core unit suite passed 5,319. Ruff format and lint passed on both files. [Installed replay](evidence/replay.txt) lists input, baseline and candidate output digests, counts and wheel hash. Columns after old/new are stories, inputs, mapped, opaque, blockers and reserved. Candidate CLI ran twice per tip, identical JSON. Both installations used isolated Python 3.13.9 with network denied and no publication. Candidate files matched wheel and changed module matched candidate Git. Old Core wheel SHA-256 628890138a7141997c784486cb342ad4129e1a49026aae8b99549d7f1306154d.

For each tip run the installed console script with --json migrate v0 --dry-run --tip TIP --planning-branch planning --default-branch trunk. Compare every output field and ordered map_v0 models after moving just the ten reviewed events, removing their required blockers and updating counts. Check source bytes and all 52 reservation predicates and a free key. Prediction remains unavailable without declaration. Zero remote effects from replay. No apply.

## Test

[PR #1450](https://github.com/kburson/aitm/pull/1450) read back against the declared base with candidate 17bd2d0e3dc841df8a728096de2474978027ab92. Clean source. 15 adjacent integration checks passed across test_v0_cutover, test_c46 and test_review_import. No new integration tests.

## Independent review

All 29 applicable jobs passed and five publication or downstream jobs were skipped. [Core](https://github.com/kburson/aitm/actions/runs/51723875690) and [signed CI](https://github.com/kburson/aitm/actions/runs/51723875671) passed. Trusted trunk verifier passed on the exact head and base. Fourth installed comparison against 51486a8a6 preserved the same delta after the Test checkpoint. The SAR record is separate from independent XPR.

[Direct Grok 4.7 High PR XPR](../source/reviews/1445-source-xpr-01/reviewer-response-1.md) independently accepted head 17bd2d0e3dc841df8a728096de2474978027ab92 on the first round with no open findings. The review includes the literal path clarification. Core validated the declared-manual source record. No native GitHub approval or broker receipt claimed. [Signed CI verification](../source/reviews/1445-source-xpr-01/verified.json) covers synthetic merge a4cd7074ba7f1bbdb104638f0a3f139292df0110 with tree a52f7f12bcb637fe1922be7481c127f505f31912 equal to the reviewed candidate. [Checks](../source/reviews/1445-source-xpr-01/checks.json) · [Self-assessment](../source/reviews/1445-source-sar-01/review.md). Ordinary admission repeated clear before merge.

[Delivery verification and sign-off](../retro/close.md) · [Agent Cost](../retro/cost.md)
