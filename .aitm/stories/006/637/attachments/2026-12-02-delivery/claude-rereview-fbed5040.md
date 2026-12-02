# Re-review: #637 installer unit tests, `249b9c7e..fbed5040`

**Verdict: PASS.** Both blocking findings are resolved with test-only changes. All recommended items and most optional cleanups are addressed. No new blocking issue was introduced. This is a read-only review: I ran no tests, and the 252-test run, the coverage figures and the 17 perturbation failures are the author's claims.

## B1: custody doubles now fail at the right gates (resolved)

**`test_lifecycle_preserves_recovery_journal_when_custody_is_lost`** covers `activate`/`recover` × `before-stop`/`before-clear`/`journal-directory`.

- **Loss before stop.** `guard.check` always raises.
  - It asserts `stop` and `start` are never called and the plist is unchanged.
  - For `recover`, the journal must be byte-identical. For `activate`, the published journal must still hold the `prior`/`candidate` pair, which also proves the check comes after the evidence is published.
  - The loss persists, so activation's own recovery attempt cannot stop the service either.
  - Unconditional `stop.assert_not_called()` is at least as strong as the `effects == []` I suggested, because `plist == before` rules out a `replace` without a stop.
- **Loss before journal deletion.** `[None, loss]` lets the pre-stop check pass and fails the next one.
  - It asserts the full swap happened (`start` once with the post-state runtime and plist) but `("clear",)` did not.
  - Exhausting the list would raise `StopIteration`, so an extra `guard.check` between the two gates would fail the test rather than hide.
- **Directory check before clear.** `directory.check` always raises yet the swap completes, so the only consulted call is the one in `_clear_record`. Clear is then asserted absent.
- **Regression controls.** All five map to the intended parameters.

**`test_prune_refuses_when_current_custody_cannot_be_verified`**

- **Lease and backup-pin cases.** The side effect asserts `verify` and `_wheel` already ran before raising. This pins the check to the post-verification position, which is stronger than I asked for: a check moved ahead of `verify_backup` now fails too.
- **Running-job case.** It asserts `inspect(agent, _NEW_PLIST)` exactly once and that `pin` was never called.
- **All cases.** No `remove`, no `fsync`, and plist and journal unchanged.

## B2: exact registrations authorized by stop and inspect (resolved)

- **Activation test.** It now asserts `inspect.assert_called_once_with(agent, previous)` and `stop.assert_called_once_with(agent, previous)` for every action. `assert_called_once_with` also rules out an extra candidate inspect or stop.
- **Stop/uninstall test.** It asserts `inspect(agent, original)` exactly once, and `stop(agent, original)` exactly once when `have_plist and not dry_run`, otherwise not called.
- **Regression controls.** `activate-stops-candidate`, `activate-inspects-candidate` and `stop-without-owned-registration` all fail as intended.

## Recommended and optional items (resolved)

- **R1 writer retry.** The context-manager guard tracks `held`. `acquire_guard` asserts the previous guard was released, and `sleep` asserts nothing is held. The deadline case checks that the error is the same `WriterActive` instance, that `sleep` and `pin` are not called, and that the guard is released.
- **R2 dry-run probe.** It requires exact argv, env and timeout. `call_count == 1` is checked inside the side effect, which works because `Mock` increments the count before invoking it.
- **R3 surface walk.** It adds a top-level file, a `bin/python3` entry and a `lib64 -> lib` link.
- **Fake `stop` now disables and `start` re-enables.** The first-install recovery test now requires `("disabled", False)` and a final `disabled == False`, which catches the stale-snapshot regression.
- **Prune relocation ordering.** The initial `outside` pair is asserted before the wheel read.
- **Exact `iterdir()` contents** replace the `.publishing-*` glob.
- **Non-private stage `fstat` case.** It expects `LedgerError`, no `replace`, no stage fsync, `remove-stage` as the last operation, and the prior plist preserved.
- **Autouse host-IO denial** in the lifecycle module covers `_pin_directory`, `_lease`, `project_guard` and `subprocess`.

## Non-blocking notes

1. **Upgrade of a stopped prior service.** The activation matrix now treats `upgrade` as always loaded (`was_loaded=True`). The upgrade case with `was_loaded=False` is no longer exercised there. If no other test covers it, consider restoring it as a separate parameter.
2. **Expected `("disabled", …)` effects changed.** The recovery test now expects them only when `prior_disabled`. Since the range is test-only, this reflects production restoring the disabled state only when it differs, now that the fake `stop` and `start` mutate it. That is consistent, but worth a glance to confirm no production edit rode along.
3. **Brittle coupling, not false positives.**
   - The dry-run probe duplicates the interpreter probe source verbatim.
   - The `[None, loss]` gate assumes exactly one `guard.check` precedes stop.
   - Both will fail loudly on a harmless refactor.
