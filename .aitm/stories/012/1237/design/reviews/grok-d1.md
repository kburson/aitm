# #1237 · Independent review d1

Grok CLI requested `grok-4.7`, resolved `grok-4.7-build`. Read-only prompt with issue, artifacts and source excerpts from trunk `34bfe4994817853fdcf930a6446b506b505dee48`. No broker registration or runtime lifecycle transition.

- Session `01a2862b-60a1-7162-a159-8252ece605b5`, request `e1c0e222-9d9f-447e-9c40-e9abe95f108d`
- Prompt SHA-256 `86d9b66335e3fe0c96fe935174c9e5719f516107daf6c898590f8c1496089311`
- Stop `end_turn`, turns 1
- Spec SHA-256 `03cc756e681e189d532968f2c7d4349708dcde22be6df141f4f6934aeea23d8b`

## Reviewer response

The design is **REQUEST_CHANGES**. No implementation plan was supplied, so there is no plan verdict.

## Design — REQUEST_CHANGES

The contract for the 14 IDs, read-only verifiers versus per-field updates, local versus hosted proof, first-fail hold, and adoption by copying IDs into existing workflows matches the story. The defects below are feasibility, ordering, and recovery conflicts with the source excerpts.

1. **Init omission contradicts `setup/init.py`.** `_allocate` raises unless `request.workflow` is set (`"A new installation requires --review-policy and --workflow."`). The design tells a new install to treat omission as packaged workflow bytes, then says never inject slots on load. **Fix:** Keep init strict. Ship the 14 IDs only inside the packaged workflow document the operator passes as `--workflow`. State that path and that a fresh install is verified by loading that document, not by a new omission branch.

2. **Edge placement is allowed by the validator the design relies on.** `obligations._check_slots` checks `edge.guards` with placement `"onExit"`. Slots declared `("onEnter", "onExit")` therefore pass on edges, prepare, and actions are a different kind, but edges are not rejected. **Fix:** Add an explicit denylist: these 14 IDs are illegal on `edge.guards`, `edge.prepare`, and `state.action`. Test that rejection. Do not treat `"onExit"` in the slot as “state exit only.”

3. **Readback-after-updates is not enforceable with `_check_predecessors`.** That pass intersects facts on every incoming route and only records `produced_evidence` after `required_facts` are already present. A same-edge “update then readback” rule does not cover an update on an earlier state that is outside the terminal traversal, and modeling readback as requiring update facts fails routes that never ran that update. **Fix:** Validate each full traversal (source `onExit`, edge guards, target `onEnter`) and reject an update after `verify-readback` on that traversal. Keep readback’s required observations equal to update targets on that same traversal plus the pinned comparison scope. Do not use predecessor-fact intersection for this rule.

4. **Journaling these guards into the epic close batch breaks aggregate custody.** `delivery/aggregate_source.py` requires the ordinary close batch to be exactly `signoff`, `outcome`, one `core.guard.evaluated` (`terminal-disposition-valid`), `state.changed`, and `len(record.guards) == 1` with the same read-set digest. **Fix:** Leave that batch shape unchanged. Store the 14 decisions and reconciliation receipts outside that event sequence. Extend tests to replay `read_aggregate_close` and `verify_aggregate_close_request` after a housekeeping close.

5. **Epic measurement still has a Done cycle unless the preimage is the only input.** `read_aggregate_close` holds unless `lifecycle_state == "done"`. Live signoff already calls `aggregate_children` on the pre-terminal snapshot. **Fix:** State that qualification uses that pre-terminal aggregate (or leaf delivery proof) and a frozen cutoff stored on the intent. Post-commit acknowledgement may read the committed terminal operation. Retry of the same intent reuses the stored cutoff. Do not let `build_report` take a new clock from a later Done timestamp.

6. **Recovery and `dispose` cannot run the cross-story updates.** `signoff._sign` refuses recovery when `origin`, siblings, or related reads are present. `dispositions.dispose` writes a terminal outcome and does not run `_guards`, and its contract forbids dependent status side effects. `update-linked-pr` and `update-blocked` write child links and dependent blockers. **Fix:** Run the 14 decisions on signoff, dispose, and recovery only as checks. Perform sibling link and blocker writes only on ordinary delivery finalization. On recovery and non-delivery, skip those writes and record that skip. Reopen still reconciles a projection only if that projection was actually recorded.

7. **Disabled guards and replay still hit I/O if implemented on today’s call path.** `ProfileValidation.valid` is true when every problem is `capability-unavailable`, so a disabled ID in `onEnter` still validates. `signoff._guards` then calls `story_exit_guards`. `GuardDecision` has no proposal or delta field. Replay cannot both “consume retained proof only” and “bypass caches” for `verify-readback`. **Fix:** Short-circuit disabled IDs before any port call. Treat the packaged profile as ready only when `available` is true. Extend the coordinator payload, not `GuardDecision`, for write proposals. Live readback bypasses caches; replay and dry-run compare retained receipts and send nothing.

8. **Acceptance witnesses omit the source regressions.** “Every composition and failure in the story” does not cover aggregate batch shape, `.valid` versus `.available`, edge denylist, dispose with no sibling writes, recovery with no related reads, or replay without a provider send. **Fix:** Add those as named tests, plus one controlled adapter round trip: field readback, partial write, timeout-after-success probe, and retry only when unsent or idempotent.

No implementation plan artifact was in the materials. After the design changes, a plan needs an order: registration and denylist, packaged workflow, coordinator proposals, close-batch compatibility, then provider retry tests.
