# #1457 delivery records

## Current configuration replan · 25 December 2026

[Owner requirements](../../../000/1/design/product-requirements.md) · [Revised design](../design/configured.md) · [Revised plan and conditional estimate](configured.md)

Codex author and responder. Independent direct Grok CLI 1.0.112, grok-4.7 with high reasoning selected, separate sessions per target, 20 rounds allowed per review. Manual assurance. All eight findings closed in round two. Core reconstruction, policy and exact committed digest checks passed. Earlier admission evidence and four-hour cumulative stop remain in force. The reviews approve documents only.

- [design verdict](../design/reviews/1457-design-xpr-20261225-config-direct/reviewer-response-2.md) · [validation](../design/reviews/1457-design-xpr-20261225-config-direct/validation.txt)
- [plan verdict](../plan/reviews/1457-plan-xpr-20261225-config-direct/reviewer-response-2.md) · [validation](../plan/reviews/1457-plan-xpr-20261225-config-direct/validation.txt)

## Replan review cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design round 1 | 185033 | 8832 | 16423 | 18207 | 0.04981136 | unknown |
| Grok 4.7 High design round 2 | 184187 | 8832 | 42055 | 16381 | 0.06351608 | unknown |
| Grok 4.7 High plan round 1 | 177042 | 8832 | 17903 | 14554 | 0.04336564 | unknown |
| Grok 4.7 High plan round 2 | 186195 | 8832 | 41951 | 17389 | 0.06550168 | unknown |
| Known subtotal | 732457 | 35328 | 118332 | 66531 | 0.22219476 | unknown |

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.

## Earlier reviews and admission hold

- [plan verdict](../plan/reviews/1457-plan-xpr-20261225-child-direct/reviewer-response-2.md) · [validation](../plan/reviews/1457-plan-xpr-20261225-child-direct/validation.txt)
- [design verdict](../design/reviews/1457-design-xpr-20261225-child-direct/reviewer-response-3.md) · [validation](../design/reviews/1457-design-xpr-20261225-child-direct/validation.txt)
- [Subject choices and independent advisory recommendation](subject-options/assessment.md) · [Grok response](subject-options/recommendation.md)
- [results verdict](../plan/reviews/1457-results-xpr-20261225-child-direct/reviewer-response-1.md) · [validation](../plan/reviews/1457-results-xpr-20261225-child-direct/validation.txt)

[Results](results.md) · Hold reviewed. No delivery credit.

## Agent Cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design round 1 | 197413 | 8832 | 14359 | 16006 | 0.0439178 | unknown |
| Grok 4.7 High design round 2 | 103674 | 8832 | 34516 | 7798 | 0.04088024 | unknown |
| Grok 4.7 High design round 3 | 54222 | 43264 | 12008 | 4353 | 0.02440044 | unknown |
| Grok 4.7 High plan round 1 | 197029 | 8832 | 15339 | 16427 | 0.04544304 | unknown |
| Grok 4.7 High plan round 2 | 144936 | 8832 | 36999 | 11854 | 0.05084292 | unknown |
| Grok 4.7 High results round 1 | 170476 | 8832 | 17481 | 17415 | 0.04891512 | unknown |
| Known subtotal | 867750 | 87424 | 130702 | 73853 | 0.25439956 | unknown |

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.

[Owner authorization superseding the pilot and #1457 budget hold](../../1457/plan/authorization.md)

## Installed namespace verification

[Design supplement](../design/namespace.md) · [Grok 4.7 High acceptance after NS-1 and NS-2](../design/reviews/1457-design-xpr-namespace/reviewer-response-2.md) · [Portable validation](../design/reviews/1457-design-xpr-namespace/validation.txt)

[Implementation steps](namespace.md) · [Plan review](reviews/1457-plan-xpr-namespace/validation.txt) · [Review usage](namespace-costs.md)

## Merged implementation and partial results

[PR #1462 review and trusted verification](../source/reviews/1457-source-xpr-01/README.md) · [Result](configured-results.md) · [Grok 4.7 High XPR](reviews/1457-results-xpr-ports/reviewer-response-1.md) · [Portable validation](reviews/1457-results-xpr-ports/validation.txt) · [Combined review costs](../story.md#agent-cost)

The adapter landed on trunk. The owner has not selected a useful parent and sole leaf. Keep the full disconnected rehearsal and story open. Recheck the current graph and budget before that rehearsal. At 21:47 UTC about 54 minutes elapsed since the 20:53:13 authorization, including external waits. No exact active-time measurement. No live authority.

## Blocked-By preview

26 December 2026 · Owner selection resolved for disconnected rehearsal only. [Partial result](preview/results.md) · [Replay instructions](preview/evidence/README.md) · [Validated targets](preview/validation.txt) · [Checksums](preview/SHA256SUMS).

| Exact subject | Direct Grok 4.7 High XPR | Disposition |
|---|---|---|
| [Simulated design](preview/docs/design.md) | [Round 1](preview/reviews/design/reviewer-response-1.md), [round 2](preview/reviews/design/reviewer-response-2.md) | F1 and F2 addressed, accepted |
| [Simulated plan](preview/docs/plan.md) | [Round 1](preview/reviews/plan/reviewer-response-1.md) | Accepted |
| [Hold report](preview/results.md) | [Round 1](preview/reviews/results/reviewer-response-1.md) | Accepted without delivery credit |

Each folder includes prompt, direct response, author disposition, CLI usage, time bounds and declared-manual portable replay. Codex authored and responded. Separate direct Grok sessions, limit twenty rounds each. Raw transport remains private. [Updated cost table](../story.md#agent-cost).

The reviewer agreed that the order is impossible on this route. The reviewer also flagged the message about no authored changes. [Core sync](https://github.com/kburson/aitm/blob/c3288a95b1e71486e81db00209133bdb75594a8c/packages/aitm-core/src/aitm_core/store/sync.py#L661-L666) returns COMPLETED for that message. The unmet aggregate prerequisite is independently reproduced. A later successful promotion remains unproven. No order change applied.

From 04:10:23 through 04:26 UTC plus the prior 54 minutes and 14 seconds, about 70 minutes elapsed in the two execution windows, including waits. Counting the four new provider durations separately as well remains within the ten-hour limit. Exact active engagement unknown.

Preserved driver whitespace, CSV line endings, the original review prompt and unified diff context verbatim. Git whitespace warnings in those four evidence files are expected. Verified the staged file hashes.

## Configurable workflow correction

[Owner direction and corrected eight-state default](workflow-direction.md) · [Design supplement](../design/workflow.md) · [Direct Grok 4.7 High design review](workflow-xpr/design/reviewer-response-2.md) · [Portable validation](workflow-xpr/design/validation.txt). The earlier Dev-before-issuance order is withdrawn. The installed refusal remains historical evidence. No delivery or live authorization.

[Implementation plan](workflow.md) · [Direct Grok 4.7 High plan review](workflow-xpr/plan/reviewer-response-3.md) · [Portable validation](workflow-xpr/plan/validation.txt). Accepted on the third round. Fresh installs only for the corrected eight-state template.

[Accepted partial results](workflow-results.md) · [Grok 4.7 High disposition](workflow-xpr/results/reviewer-response-2.md) · [Six portable validations](workflow-xpr/validation.txt) · [Reproduction](workflow-xpr/evidence/README.md) · [Candidate diff](workflow-xpr/evidence/candidate.diff) · [Checksums](workflow-xpr/SHA256SUMS) · [Agent cost](../story.md#agent-cost).

The parent design and plan and child design are under [subject](workflow-xpr/subject/). Codex authored and responded. Separate direct Grok 4.7 High sessions with a twenty-round limit per target. Preserved original prompts and diff whitespace. No PR review or live credit. After the report cutoff the broader optional Core integration run was interrupted by the author after 1,900 seconds and six passes to bound the disconnected work. The full integration suite remains unverified. The separate installed packaged walk passed. Through 05:47 UTC the three execution windows total about 123 minutes including waits. No exact active author measurement.

26 December · [PR #1463](https://github.com/kburson/aitm/pull/1463) merged as [01eecb693](https://github.com/kburson/aitm/commit/01eecb693ac8006f5d1c9598ba2e68ddc662fbc7). [Author review, direct Grok 4.7 High XPR, CI, trusted verifier and landing proof](../source/reviews/1457-source-xpr-02/README.md). Updated the tooling registry expectation after initial CI. No usage package edits. About 148 minutes across four execution windows including waits through 06:12 UTC. Active effort is approximate. #1457 remains open in Dev. No live rehearsal or subject operations.

26 December · [Continuation results](remaining/results.md) and [direct Grok 4.7 High records](remaining/README.md). Both simulated subjects reached Dev. Three additional mapped Status effects recovered exactly once. No candidate capture for Review. Leave terminal checks and delivery open. About 181 elapsed minutes across five windows including waits.

26 December · [Disconnected Blocked-By rehearsal](fixture-preview/results.md) and [direct Grok 4.7 High reviews](fixture-preview/README.md). Both synthetic subjects reached Done with 14 checks each, separate terminal validation and confirmed projection actions. Repeated reads matched. No live operations, product change or hosted acceptance. #1457 remains open. Through 08:15 UTC, about 260 cumulative elapsed minutes including waits. Exact active effort and billing are unknown.
