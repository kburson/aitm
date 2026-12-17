# #1237 · Independent review both3

Grok CLI requested `grok-4.7`, resolved `grok-4.7-build`. Read-only prompt with issue, accepted design, prior review and revised plan based on trunk `34bfe4994817853fdcf930a6446b506b505dee48`. No broker registration or runtime lifecycle transition.

- Session `01a28633-ee26-7bd3-986f-6aec9da3ec5e`, request `9a570c40-536f-4331-84d1-0bde1aaa1f34`
- Prompt SHA-256 `c6faed95176743cfa051cc0ac05242ff9d84a1d38d56b984e08c8bd48aa53d77`
- Stop `end_turn`, turns 1
- Spec SHA-256 `c92220a5f9533ecd555af1cd4c9a20f7ac6b47b483b45129e17a23fb34d25852`
- Plan SHA-256 `90c9d6f36349dc70451c02b8317a11f53038f33111b785482421f5cccef592b5`

## Reviewer response

**Plan: REQUEST_CHANGES.** The five prior fixes are in the plan and are test-locked. Four design constraints can still pass those tests.

The prior fixes now show up as follows:

1. Synthetic disposal is validated: every nonterminal source exit, disposal edge, and `lifecycle.non_delivery` entry, including a load failure when exit readback is followed by an entry update.
2. `blocked` maps to `SignoffRefused` or `DispositionRefusal` on leaf, epic, spike, disposal, recovery, and reopen, with the report fields kept. `unavailable` stays a separate outcome.
3. Manifest verification and the frozen cutoff run only when the pinned traversal selects these IDs. Legacy reconstruction keeps `source.terminal.ts`, both paths assert `request_digest`, and the manifest stays out of `guard_reads`, `Operation.guards`, and the close read set.
4. Core holds the only claim. The adapter must take the one-shot capability with zero host claims. Lost-reply is one send. A crash between claim and adapter call does not resend.
5. Direct `_allocate(..., workflow=None)` still raises. Only fresh `prepare_init` may substitute bytes. A custom profile stays byte-identical on load, upgrade, and reconfiguration.

Remaining blockers:

1. **Dry run and replay can still consume the claim.** Section 3 requires a durable claim before any send, and a crash after claim consumes the one-shot even when dispatch is uncertain. The tests only assert zero sends for match, dry run, and replay. The design says dry run and explain do no persistence. A preview that records `claimed` then skips the send makes the later real attempt look consumed and unknown, so it never sends. State that preview, dry run, and replay must not write or consume the Core claim, and test that a later authorized reconcile still sends once.

2. **Reopen does not reverse a recorded blocker projection unless the guard runs again.** The design says that when dependency updates ran on terminal entry, reopen reconciles that recorded projection even if `update-blocked` is not on the exit list. Section 5 checks “reopen restores only applicable blockers” and one dependent mutation while a queued projection is active. That passes if restoration is only a second guard run. Require reversal of the recorded entry effect when the guard is absent from the reopen exit slot, and require that queued actions still cannot rewrite those fields.

3. **A missing overflow child can be written inside close.** The design says never mutate child links, and `update-linked-pr` only accepts an epic cap when the full ledger, the limit, and exact child attribution are retained, with missing child links refreshed separately. The adapter test allows “one missing overflow child” plus “no unrelated writes,” which still passes if the parent close writes that child link. Assert the close batch does not change child links, and that a missing overflow child is a hold with a separate repair.

4. **External Done without native proof is only a doc item.** Review focus 6 and design step 6 require an audit to report auto-close before authority, and board status that disagrees with native state, without synthesizing success. No task implements or tests that. The #1199 replay checks blank fields after manual repair, and `housekeeping.md` only adds a checklist. Add a named case that this drift is reported and does not become a successful close.
