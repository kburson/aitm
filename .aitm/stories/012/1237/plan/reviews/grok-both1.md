# #1237 · Independent review both1

Grok CLI requested `grok-4.7`, resolved `grok-4.7-build`. Read-only prompt with issue, artifacts and source excerpts from trunk `34bfe4994817853fdcf930a6446b506b505dee48`. No broker registration or runtime lifecycle transition.

- Session `01a2862c-b6ee-7ac3-9e98-cf58acafe930`, request `e71f08fd-4fda-4f2e-99bf-3c47e2cea501`
- Prompt SHA-256 `d2fdc4d9160db79b6055fe7c6e511bea5a19bc8ae9e63b0eadb505a74b22136e`
- Stop `end_turn`, turns 1
- Spec SHA-256 `03cc756e681e189d532968f2c7d4349708dcde22be6df141f4f6934aeea23d8b`
- Plan SHA-256 `e29e5c3519691d8e9937c08f9b7c555c87044a63cc7bd0dc33fa2a88263d76e1`

## Reviewer response

**Design: ACCEPT.**
**Plan: REQUEST_CHANGES.**

The design matches the story: fourteen independent IDs, default Done entry after the existing terminal check, read-only verifiers, per-update confirmation, readback last, no new config file, no #1238, no backfill, and closeout that does not need the parent Done event it is creating. The plan’s sequencing and tests miss several source constraints, so an implementer can go green and still violate the story.

### Plan defects

1. **Edge slots validate as `onExit`.** In `machine/obligations.py`, `_check_slots` checks `edge.guards` with placement `"onExit"`. Slots limited to `("onEnter", "onExit")` still load on an edge. The design forbids action, prepare, and edge placement. **Fix:** reject these fourteen IDs on `state.action`, `edge.prepare`, and `edge.guards` in `obligations.py`. Test `verify-size` on an edge and expect a load failure. Do not rely on `CapabilitySlot.placements` alone.

2. **Default Done list can drop contract guards.** `_check_contract` requires `core.closeout.complete` on the source side of the terminal edge and `core.closeout.terminal-disposition-valid` on the target `onEnter`. §1’s “exact ordered tuple” is only the fourteen rows. **Fix:** packaged bytes and `test_housekeeping_defaults` must assert existing actions and exits unchanged, source `core.closeout.complete` still present, and Done `onEnter` equal to `(terminal_guard, *HOUSEKEEPING)`.

3. **`ProfileValidation.valid` ignores missing guards.** `valid` is true when every problem is `capability-unavailable`. `dispositions.py` `dispose` allows the route when `validate_profile(...).valid`. Unregistered housekeeping would not block disposal. **Fix:** keep that `valid` behavior for legacy profiles. On signoff, dispose, recovery, and reopen, unresolved selected housekeeping is `unavailable` and prevents commit. Test an unregistered ID on each of those routes.

4. **Close-batch custody cannot absorb these results.** `delivery/aggregate_source.py` requires ordinary types `(signoff, outcome, guard.evaluated, state.changed)` and `len(record.guards) == 1` for `HOSTED_DELIVERY.terminal_guard`. §5 says both “unchanged aggregate event shape” and a result manifest. **Fix:** state that housekeeping journals and `Operation` writes stay outside that batch and outside `Operation.guards`. Add a fixture that a fourteen-guard close still satisfies `read_aggregate_close` / `verify_aggregate_close_request`.

5. **Readback can be evaluated on pre-write facts.** §2’s `evaluate(call, facts)` shares one `Facts` object. The story requires drift detection after an acknowledged write, and each update must confirm itself before the next slot. **Fix:** in §5, build each later slot’s facts only after that slot’s claim, send, and reobserve. Put the drift case in `test_housekeeping_operations.py`, not only the GitHub round trip.

6. **Retrospective and signoff are not on the snapshot yet.** `_guards` reads blobs before the retro write in `_sign`. A current-cycle retro supplied as `RetroInput` would fail, and a previous cycle’s stored retro could pass. **Fix:** bind `RetroInput` and the current signing request into `Facts` before evaluation. Test both cases, including reopen where exit uses the old cycle and entry uses the new one.

7. **Terminal actions can double-apply Blocked-By.** `_sign` queues `state.action` on the same close that would run `update-blocked`. The design says a queued action must not satisfy an entry check. **Fix:** specify that projection actions stay queued and do not count as this guard, and that dependent writes are owned by `update-blocked` only. Test one dependent update, not two.

8. **Missing story cases.** **Fix:** add tests for a shared multi-story batch (no double-counted receipts; one failure does not pass siblings), hosted refusal when only local proof exists, disabled guards doing no reads and no writes, and an explicit unknown policy that still cannot waive an unconfirmed write. State that omitted `--workflow` applies only to new init. Load and upgrade must leave custom workflow bytes unchanged.
