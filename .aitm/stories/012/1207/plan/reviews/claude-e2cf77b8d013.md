[15:14:33]
VERDICT: PASS

This is a static review of the supplied diff and sources. I ran nothing and infer nothing from the green CI list. The pins match: head `e2cf77b8`, tree `5f37bbd9`, base `ea38ac97`, CI tested merge `cd60b9f1`.

**Why no material blocker**

- **Non-circular close.** `metrics/close.py:advance` and `metrics/service.py` freeze the intent, then look up and send under `Store.sending()`, and send only on proven absence. `_before_send` rechecks the authenticated prefix, proof, gates and dispositions before an absent retry. `_seal` appends the report only after the authenticated receipt matches the stored intent and the journal shows verification, then notification, then ack. The ack must name the notification in `causes` and carry the same key, route and attempt. Wrong, early and swapped receipts hold.
- **Replay.** `Store.seal` does a compare-and-swap on the predecessor and the unique manifest. `save_receipt` and `save_intent` reject conflicting rewrites. Recovery after a lost reply recomputes the same manifest and returns the same digest.
- **Dimensions.** Provider rows are joined by original occurrence (`reconcile.py:_join`). A bad usage row degrades to `invalid_usage` for money and tokens only. Timing stays verified, and a missing price leaves it intact. Missing terminal checkpoints downgrade timing and effort via `qualify_clock` but not the provider measures (`test_missing_terminal_timing_preserves_verified_independent_usage`).
- **Core stays optional.** Core imports no Usage code. With no host, `metrics` returns `unsupported_timing`. The new route and its 58-route audit are accounted for.
- **Oracles.** The tests derive their expected values from timestamps, not the reducer: 18,000,000 ms for the root, 3,600,000 ms for the child, effort 8, occupancy 10.
- **Board guard.** `GitHubBoardWriter` and `apply_item` now fail closed on unresolved ownership. The check runs before the read and again before each mutation, and a test covers losing the grant mid-update.

**Alleged-bug checks against Python 3.13 and Pydantic 2**

- **`with self.db:` plus explicit `BEGIN IMMEDIATE`.** This is valid under legacy transaction control. The SELECTs before it open no transaction, and the exit commits or rolls back.
- **`model_copy(update=...)` skips validation.** Not a defect. `Record` sets `revalidate_instances="always"`, so `Report(...)` revalidates each `Measure`. `Store.verify` also re-decodes and re-encodes the canonical bytes.
- **Strict `Nat | DecimalText`.** `int` durations and `str` amounts both fit the union.
- **`dispositions()` conditional chain.** It parses as intended.
- **`except Undisposed` before `except ValueError`.** The ordering is correct.
- **`zip(strict=True)` in `_check_prefix`.** A length mismatch raises `ValueError`, which is a hold, not a crash.
- **`gates()` shadowing its own name.** It is a local rebinding and harmless.
- **Callable-class default on a frozen dataclass.** Valid.

None of these produces a defect.

**Non-blocking improvements, in priority order**

1. **Timing is over-coupled to roster gaps.** `close.py:gates` puts `missing_assignment` and `missing_release` into `prepared["gaps"]`. `reconcile.py:projection` passes those as `timing_gaps`, and `qualify_clock` downgrades every verified measure. Example: a worker release is missing and nothing is parked or owner-blocked. The pickup-to-ack clock (18,000,000 ms in the tests) goes partial even though both endpoints are evidenced, and the host must accept `actual` as a gap. This is conservative and never produces a false verified value. It does cut against "preserve independent valid dimensions" and the reducer's own `incomplete_activity` rule. Routing roster gaps to effort only would fix it.
2. **A stranded unsent intent has no exit.** `Store.save_intent` has a unique slot per `(project, root, story, cycle)`, and `recover` requires an equal `delivery_pin`. If native proof is revoked or gates change after freeze but before any send, a new generation hits `intent_conflict`. A reopen needs a prior ack, which never happened. The state is held, which is safe, but no operator path exists. Add an explicit abandon record that is valid only after lookup proves absence.
3. **Timing cutoffs are relabelled.** In `service.py:_seal`, every timing measure takes `max(result.cutoff_ms, usage.cutoff_ms)`. A later provider watermark overstates the timing evidence cutoff. Keep per-dimension cutoffs.
4. **A producer with an empty chain can never be certified.** `Checkpoint.head` is required, and `_stream` demands `cp.head == head`, which is `None` for an empty chain. A superseded revision whose producer wrote nothing therefore yields permanent `missing_checkpoint`.
5. **Test gaps.**
   - The checklist says independent billing and token evidence stay complete without terminal checkpoints "at both endpoint types". The diff tests only the root (`Host()`); `child=True` is covered only by the lost-ack case.
   - `Host` defaults to `accept_gaps=tuple(Basis)`, so most cases never exercise disposition refusal.
   - `Undisposed` reports only the first undisposed row's owner.
   - A late `capture_gaps` change after freeze alters `delivery_pin` and cannot be recovered on the same key.
6. **CI flake.** The hosted `test_native_inventory_rejects_raced_membership_and_replaced_inode` failure was retried green and attributed to #1203. It should have a tracking issue instead of a second retry.

No live qualification, board activation or training is claimed, and none is implied by this verdict.
