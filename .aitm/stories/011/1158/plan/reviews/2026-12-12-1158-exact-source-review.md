# PR #1160 revised exact-head source review

**PASS for source merge authorization.** Reviewer is OpenAI Codex, GPT-6 as identified in this session. The internal model variant and reasoning effort are unavailable to this reviewer.

- Candidate head `2318705827cc0463e41672dd1e729ce489335a78`
- Literal target `codex/491-integration` at `129e8c05a4d0e17ddd43b50e3658f85e8c141652`
- Reviewed and tested tree `bab8dae9c2187976eedf4895b8062f93f288e7f0`
- Hosted merge candidate `5c9af9783d9c7b8dc462c22d5996906682e80907`

The checkout was clean, the diff passed whitespace validation, and the merge base and live PR target both matched the literal target tip. The hosted merge candidate has the expected parents in order and matches the reviewed tree. [PR #1160](https://github.com/kburson/aitm/pull/1160)

## Prior finding closed

`packages/aitm-core/src/aitm_core/store/validation.py:415–422` now handles `UnknownTree` from the optional candidate proof by returning false. The same full walk used for a failed connectivity proof then runs and determines the outcome. The exception handling is local to the optional proof. The full validator retains its existing handling of `UnknownTree` raised during actual candidate validation.

`packages/aitm-core/tests/unit/test_c06_workflow.py:443–489` covers both proof failures. Its candidate-tree case consumes a single `UnknownTree` for the candidate after a successful connectivity result. The test then verifies transaction completion and checks that validation visited the previous planning commit twice and the candidate once, which distinguishes the full fallback from last-edge reuse. The new regression node is present in the exact guarded inventory. The code and unit test are the entire corrective delta. I found no remaining merge-blocking source issue in the corrected branch.

## Qualification verified

- GitHub reports all 14 checks successful across the two workflows for this exact PR head. The read-only external-call guard passed against the exact target commit. [AITM CI](https://github.com/kburson/aitm/actions/runs/49015557916) · [Core CI](https://github.com/kburson/aitm/actions/runs/49015557857)
- GitHub verified the signature on planning commit `2270b80df8ed0dcd23e0543d913b2dfad8189701`. All six local receipt hashes match. Each receipt has eight worker inventories that match the controller's 4,261 unique node IDs and exactly one successful call per node in aggregate. Setup took 7.100 s. The measured runs had a 7.227 s median and a 7.788 s maximum. All five transition evaluation-plus-commit measurements passed, with a 687.134 ms maximum. The warm read medians passed at 443.889 ms for show, 432.472 ms for list and 1,206.926 ms for explain. [Signed requalification evidence](https://github.com/kburson/aitm/blob/2270b80df8ed0dcd23e0543d913b2dfad8189701/.aitm/stories/011/1158/plan/2026-12-12-1158-reference-laptop-requalification.json)

This source re-grade verified existing exact-head test artifacts. No Git or GitHub state was changed in this review.
