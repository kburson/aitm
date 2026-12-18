# #1245 · Migration rehearsal

Codex signed off on [PR #1252](https://github.com/kburson/aitm/pull/1252) after [Grok acceptance](../plan/reviews/source.md), [hosted checks](pr-checks.json) and [trusted verification](verified-pr.json). Both parents and the exact reviewed tree matched default branch merge e743ef7f14b1a3253f5fecc0ed6e8f23c7baf7d2. [Private build](qualification.json) passed 4,861 Core and 121 provider tests. Revert via a reviewed forward change if needed.

## Rehearsal and proposed decisions

[Inventory and receipts](rehearsal.json) pin planning 3ed822db4. The initial 136 findings across 93 stories included 84 cutover findings. Parsing the evidenced legacy formats reduced these to 64. Preserve #1141's split using 69e9fc292 and 30504a1d1. Carry the 52 issuance findings for #470–521 separately. Keep those plan keys reserved and their issuance fenced. No inferred runtime acceptance.

Only the disconnected rehearsal used these proposals.

- For 56 one-sided dependencies mirror 51 observed links, retire the stale #119 dependency on #295 superseded by #300 and #694 dependencies on retired #874–876. Keep #1167 dependent on #1166 from planning despite the missing GitHub relationship pending owner confirmation.
- Remove stale memberships for #257–260 under #247 and #295 and #298 under #100. Keep #1171 and #301 respectively. Add missing #614 and #1141 memberships to #1.
- Preserve #594 and #595 as unverified header observations from d48c0891a and 5b65f02f6 or 3f58ba912 respectively. Commit time only, unknown original actors and times. Use original GitHub creation observations for #866 and #1045. No native completion inferred.

Run the installed migrate v0 dry run against the named tip, prepare in a disconnected clone with a backup planning ref, then independently move each input to verify refusal. Recreate the declaration before applying. The isolated fixture included historical test and blocked states. All 13,671 predicted file digests matched. Replay from the installed build succeeded. Restoring the local backup reproduced the original tree. Private reproduction scripts and refs retained under implementation-1243. Repeat on exact frozen refs with real committed policy in #1249. No production migration, approval or publication.

Issue remained open through native linkage. Verified Done, Delivered, empty blockers and PR #1252 after manual closure at 2026-12-18T03:29:22Z. Partial elapsed time from 03:03:41Z was 0.4281 hours. [Agent Cost](agent-cost.md) has attribution gaps. Exclude from training.
