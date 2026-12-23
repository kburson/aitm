# #1412 · GitHub protected ref updates cannot identify the designated PR in this trial

2026-12-23 UTC · Codex · [Trial protocol](2026-12-23-1412-landing.md) · [Pins and validations](delivery-checklist.md)

**Refuted for the tested route.** One approved PR can satisfy the observed protected-ref operation for a commit shared with an unapproved twin. The mutation carries no PR number. The result does not demonstrate that the normal PR merge API would accept B, or that unreviewed code was added. Both PRs contained the same reviewed sample. The missing property is attribution and enforcement against the designated PR at write time.

## What was measured

Owner 1082467, reviewer 372494290 and GitHub Actions 15368. Public synthetic repository kburson/aitm-temp-1176-fa024153e5, ID 1507979592, node R_kgDOWeHxSA. Both protected targets used strict checks, enforced administrators, one required approval, machine code owner, latest-push approval, stale dismissal and no force pushes or deletions. Normalized policies matched. The reviewer process rejected four forbidden endpoint classes locally. GitHub collaborator access could technically write. No server-side separation claim. No AITM source or credentials in the fixture.

Repeated [#1405](../../1405/plan/findings.md) against the real repository and the fixture with matching input shapes and no queue. Rechecked [#158](../../../001/133/attachments/2026-11-11-merge-fence-design-evidence.md) and the not-planned disposition of #159. An ordinary head-only merge still lacks an explicit expected base. The following measurements concern updateRefs on the fixture alone.

| Trial | Result |
|---|---|
| No approval | GitHub explicitly refused the target while awaiting the code owner. Both refs stayed at the base. |
| Approve A and the separate main control | B had no review and still reported REVIEW_REQUIRED, even though mergeStateStatus changed to CLEAN. |
| Stale marker and stale base inputs | Neither transaction changed either ref. GitHub returned a generic error for the marker and a protection error for the base. Neither error proves which predicate GitHub enforced. |
| Authorized main control | Discarded the response. Two fresh API readbacks and a separate process verified the same target, both parents, consumed marker and merged PR 3 with the exact approval. No resend. |
| Designate B locally with only A approved on trial-target | Verified identical staged objects and no B review. The conditional target and marker update succeeded. Two fresh reads showed A MERGED APPROVED and B MERGED REVIEW_REQUIRED. Both mapped to 6dc6dc25a16b08debd62127246b26e71dfdf5558 at 02:01:09 UTC. |

Stopped on this counterexample. No further head drift, withdrawn approval, changed CI at dispatch or competing stop-order races were attempted. The initial negative check does not cover CI invalidation. Marker changes are unprotected witnesses. The local designation was not an input to GitHub. No inference of production safety or generic vulnerability.

## Decision for #1176

Keep autonomous landing disabled. Do not substitute a final read, the CLEAN flag, or a successful check name for transaction enforcement. Keep the machine account for review. #1413–1415 can independently test local authorization, provision and retirement. None resolves merge. A future candidate must uniquely bind a PR to its authorized update, invalidate grants on stop or changed evidence, and demonstrate enforceable ordering with a new counterexample trial. For example, investigate rejecting equivalent concurrent PRs at an exclusive writer. A preflight query alone cannot exclude a race. Retain #1176, #1402 and #1260 gates until the owner decides how to address this gap. No automatic fallback to manual epic delivery.

Removed bot access, verified only the owner remained, zero invitations and zero open PRs. Private archive 1176-fa024153e5 restored 82 entries, all 10 branch tips, Git object checks and the empty B review record. SHA-256 manifest 582817a19da5cf012be39a6268883a7163a5ff4d71ebaceb65f2e69ae963e9bc. Time Machine inclusion verified. Owner deletion and independent absence check required before closure.
