# #1237 · Independent review both2

Grok CLI requested `grok-4.7`, resolved `grok-4.7-build`. Read-only prompt with issue, artifacts and source excerpts from trunk `34bfe4994817853fdcf930a6446b506b505dee48`. No broker registration or runtime lifecycle transition.

- Session `01a28630-00e7-7053-aba2-836643cf97ad`, request `5f90304e-0fcd-4c45-900c-2f7a95d11e72`
- Prompt SHA-256 `0584558e7b7b88f1354f3993eda72f2e377f2c05850ddee5ee76d7d696c0442b`
- Stop `end_turn`, turns 2
- Spec SHA-256 `c92220a5f9533ecd555af1cd4c9a20f7ac6b47b483b45129e17a23fb34d25852`
- Plan SHA-256 `9d0a4d6e6b821d21e1055629597258fe6785e4f2bda321ed7aa34cb1432728a8`

## Reviewer response

The review request was truncated. I'll read the remaining source excerpt before judging the revised design and plan.

**Design: ACCEPT.** **Plan: REQUEST_CHANGES.**

The revised design closes the earlier defects: init omission is resolved before `_allocate` and an explicit workflow stays authoritative; the fourteen IDs are denied on action, prepare, and edge despite `onExit` slot checks; update-after-readback is a per-traversal rule; the epic close batch stays signoff, outcome, one `terminal-disposition-valid` guard, and state change; measurement uses a frozen pre-Done endpoint; disposal and recovery hold instead of writing siblings; disabled checks do no I/O; `.valid` stays legacy while defaults need `.available`. The fourteen IDs, independent confirmations, and readback-last rule match the story.

The plan covers those tests, but five source constraints are still easy to miss and still go green.

### Plan defects

1. **Synthetic disposal is never validated.** `dispose` builds a terminal edge that is not in `profile.transitions`. §1 only walks profile destinations and reopen. A custom `onExit` readback and a Done `onEnter` update would load and then be illegal at runtime. **Fix:** in `obligations.py`, validate every non-terminal source plus the synthetic non-delivery edge plus `lifecycle.non_delivery` `onEnter`. Expect a load failure for readback-then-update.

2. **A failed check becomes “unavailable”.** In `signoff.py`, `_guards` turns every non-pass port result into `ReviewUnavailable`. §5 feeds housekeeping through that path. A size mismatch then has no field, expected, observed, or repair, and it is not a refusal. **Fix:** map `blocked` to `SignoffRefused` or `DispositionRefusal` with that report, and keep `unavailable` as unavailable. Test both on signoff, dispose, recovery, and reopen.

3. **Legacy aggregate proof is unconditional.** §5 always adds manifest verification and repins `build_report` inside `verify_aggregate_close_request`, which today rebuilds one guard and calls `build_report` with `source.terminal.ts`. Historical closes have no manifest. **Fix:** do the manifest side check and frozen cutoff only when the pinned profile selects these IDs. Leave them out of `guard_reads`, `Operation.guards`, and the close read set. Assert a legacy close still matches `request_digest`, and assert a fourteen-guard close does too.

4. **Two claim owners can stall retry.** §3 claims in the Core journal, and §4 claims again in `Host._effect`. A crash between them can look claimed and unsent. **Fix:** one claim key in the Core prerequisite transaction; the adapter sends under that key and must not open another claim. Test one write for lost-reply after send, and no send when the claim was consumed but the result is unknown.

5. **Direct init can be weakened to pass the omission test.** §6 allows a missing new-install workflow, while `_allocate` still raises when `request.workflow` is missing. **Fix:** keep a test that `_allocate(..., workflow=None)` raises, and that an explicit custom file is byte-identical on load and upgrade. Only the new-install caller may substitute packaged bytes.
