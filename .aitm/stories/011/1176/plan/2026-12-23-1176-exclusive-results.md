# #1176 · Exclusive writer trial result

2026-12-23 UTC · [Protocol](2026-12-23-1176-exclusive.md) · [Review record](reviews/exclusive.md)

## Decision

Keep one local writer for cooperating agents. Do not enable production landing. The disposable harness coordinated a normal merge of the intended synthetic PR and recovered its result without retry. It did not qualify the installed product or prove that a different writer could never act. The prior [moved base](../../../001/158/story.md), [equivalent PR](../../../014/1412/plan/findings.md) and [outside writer](../../../014/1419/plan/findings.md) limitations remain.

## What was observed

The only trial repository was public kburson/aitm-temp-1176-601e044c45, ID 1508114394, node R_kgDOWeP_2g. The create request included collaborators_only, but the empty repository initially read all. The writer applied the setting separately and verified collaborators_only before publishing any content, at checkpoints and after cleanup. Require this readback. No outside fork or third account was authorized. A repository setting and a locally rejected bot request cannot establish what GitHub would do with an eligible outsider. The contributor restriction would affect outside contributions.

The protected main branch enforced administrators, one code owner approval, stale dismissal, most recent push approval, strict Synthetic candidate check from Actions 15368 and no force or delete. No other rulesets. Owner 1082467 was the only trial publisher. Reviewer 372494290 had temporary collaborator write permission but used a separate scoped CLI session for the invitation and reviews. Local controls rejected four forbidden requests. This is cooperative agent discipline.

The #1419 model replay matched. In a separate local trial harness, simultaneous SQLite reservations on two connections admitted one proposal. Unauthorized roles and an unreserved source were refused locally. In the hosted sequence, for each head a second equivalent designation was rejected by the local writer before PR publication. The reservation key used repository, target, base and candidate. It spanned both proposed source names. Only trial-a and main existed remotely. One owner draft PR 1 (PR_kwDOWeP_2s8AAAABZUBigQ) was created. No second PR was submitted. Stop before send and sent without known outcome were exercised locally.

| Control | Observation |
|---|---|
| Synthetic negative input | Push 7bbcbd5b212f75c053f5d6be12465580a491a708 failed the data step in run 51247942139 job 158300004712 attempt 1. |
| Correction | Push 823518244fcc9044929a3ab91aea5672ec3821b9 passed run 51248009559 job 158300224609 attempt 1. Both check issuers, run actors, branch, workflow, SHA, job and step were verified. |
| Head transition | Immediate PR read failed its composite assertion after branch confirmation. Paused. Fresh REST and GraphQL reads matched the corrected head without repeating the push. Cause unconfirmed. Stale head failed comparison and the old reservation was stopped. |
| Review | Ready PR blocked with REVIEW_REQUIRED. Exact bot approval produced APPROVED and CLEAN. Owner dismissal restored REVIEW_REQUIRED and BLOCKED. A fresh approval restored APPROVED and CLEAN. These are state observations. No merge was attempted during refusal. |
| Delivery | Independent SAR and XPR accepted the exact synthetic diff. Rechecked the current policy, sole PR, review and CI. Used normal numbered merge with expected head. Discarded the response. Recorded pending stop after the command returned with the result unknown to the harness. Local duplicate request refused. This was not a concurrent server stop. |
| Recovery | Two separate processes observed PR 1 merged at 04:36:19 UTC as abc82b8cf8df77cc9d3d7d06d40470017d1db97f. Ordered parents 6eefb80b4c8ddbebc35e61ddfc42b2eabc259a3b and the corrected head. Tree fefd5049e0a687ad9318363f4e5f20617dc5624c matched the preview and reviewed head. The merged PR reported UNKNOWN mergeability. Verified actual merged state, identity, history, refs and Git objects. |

## Limits and next decision

This harness used operator-selected scripts with a single local store. It does not give lease transfer, hostile-process protection, a general installed exclusive writer, or atomic checks on the current base, PR equivalence, live approval, CI and stop. The head-only merge API does not accept an expected base. Only the synthetic default target was tested. No qualification of retarget, composed targets, retirement, installed M3 authority or real-repository self-adoption. No production or global changes. Keep #1402 and #1260 gated. Decide whether to support cooperative operational authority as a separately named assurance level. Retain strict refusal wherever simultaneous enforcement is required.

## Recovery record

Writer stopped, bot removed, owner alone, no invitations, active jobs or open PRs. Private local archive 1176-601e044c45 restored twice with 82 hashed entries, both branch tips, merge parents and tree, SQLite integrity, reviews and CI. Manifest SHA-256 1e6fd951edbf14923f480eae61e7b9af4050366d5b87a99ff4d538744418b5e4. Time Machine inclusion checked. Owner deletion requires separate confirmation and absence verification.
