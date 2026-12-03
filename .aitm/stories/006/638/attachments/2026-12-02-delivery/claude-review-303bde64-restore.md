# Review: `test_backup_restore_unit.py` @ 303bde64

**Verdict: CHANGES REQUESTED.** The tests are well isolated, and the queue tests use the real `_receipts`, `_decode` and `_encode` behind thin custody fakes. Three security guards in `backup.py` can be removed without any test failing.

## Blocking

**B1. `acknowledgment in pending_history` is never the deciding condition** (`test_backup_restore_unit.py:207-233`)
- In `historical-digest-changed`, the `receipt.digest == acknowledgment.digest` check already refuses the input.
- In `command-missing`, the `receipt.command == queued.get(...)` check already refuses it.
- **Regression that passes:** deleting `acknowledgment in pending_history` at `backup.py:527`. A PENDING acknowledgment that was never recorded in history would then be accepted.
- **Fix:** add a case `"pending-never-recorded"`:
  - queued `_COMMAND`
  - view `_view(final)` only, with no pending revision
  - ack `_ack(CommandReceipt(_COMMAND, _DIGEST, PENDING))`
  - expect `"no exact backup receipt"`

**B2. A retained PENDING candidate receipt is never exercised** (`:236-268`)
- The cases only cover `candidate_receipt` as `None` or ACCEPTED.
- **Regression that passes:** reducing `backup.py:551-553` to `if candidate_receipt is not None: continue`. A command that is still pending would then skip the replay-view, anchor and session checks.
- **Fix:** add a case `"advanced-pending"` with:
  - `candidate_receipt = live_receipt = CommandReceipt(_COMMAND, _DIGEST, PENDING)`
  - `live_view.sequence = 8`
  - expect `"different replay view"`

**B3. The `_authority` fake ignores its arguments** (`:410`)
- `lambda *_: stored.authority` accepts any pin and any names.
- **Regression that passes:** changing `backup.py:642` or `:652` to `_authority(bundle, ...)`, or to `_authority(staged, ...)`. That compares the backup against itself, which is tautological and defeats the retained-authority check.
- **Fix:**
  ```python
  def read_authority(pin, names):
      assert pin is pins[_ROOT] and names == tuple(authority)
      return stored.authority
  ```

## Consequential optional

1. **`_require_outside` is an unasserted `Mock`** (`:406`).
   - **Regression that passes:** deleting the final re-check at `backup.py:671`.
   - **Fix:** expose the mock and assert `call_args_list == [call(pins[_ROOT/"state"], _SOURCE)] * 2`. Then, in `public_swap`, assert its call count is 2.
2. **`_verify_bundle` arguments are never asserted** (`:409`).
   - **Regression that passes:** passing the root, or the wrong identity, as the staging path or `expected`.
   - **Fix:** add `assert_called_once_with(_SOURCE, _STAGING, _IDENTITY)` in the success test.
3. **The first authority comparison is unreachable as the failing check** (`backup.py:642-643`). Every authority drift is injected inside `validate_queue`.
   - **Fix:** add a drift case `"authority-initial"` where `stored.authority` differs before `run()`, expecting `"differs from the backup"`.
4. **`WriterActive` pass-through in `_restore_stopped` is untested** (`backup.py:680`). If `WriterActive` subclasses `LedgerError`, dropping it from the tuple downgrades it to a generic `BackupError`.
   - **Fix:** add a drift where `_lease` raises `WriterActive`, and assert identity passthrough with `is`.
5. **The `_session_filename` stub ignores its argument** (`:318`).
   - **Regression that passes:** passing `marker.configuration_ref` instead of `marker.session_ref`.
   - **Fix:** assert `called_once_with(_SESSION)` in the non-missing cases.
6. **The public `restore()` success and `LedgerError` paths are absent** (`:482-521`). No test checks the `restore_for_agent(ledger, source, ServiceSupervisor(ledger))` argument wiring, or the conversion of `Ledger.open` raising `LedgerError` into `"not a stopped compatible project"`. Unless another file covers `backup.py:609` and `:612-615`, add both cases. Use a `ServiceSupervisor` stub to avoid real install side effects.
7. **Vacuous assertion** (`:268`). `observe_anchor.assert_not_called()` cannot fail because the payload is never an anchor. Drop it, or add an anchor variant.
8. **Hardcoded names** (`:342`, `:372`). The literals `"state"` and `"writer.lock"` should be `backup.STORE_NAME` and `backup.LOCK_NAME`. Today, drift produces a confusing `KeyError` instead of a clear failure.
9. **Guard release is not verified after failures.** `held` stays private to the fixture. Expose it and assert `held == set()` after `pytest.raises` in the drift test. This proves the guards unwind on refusal.

## Fine as written

- **Fixture scope:** function scope throughout.
- **Patching:** all patches go through `monkeypatch`, including the class-level `Ledger.as_of`, `Ledger.command_receipt` and `Ledger.open`, so teardown is automatic.
- **Shared state:** no mutable state is shared across tests, because module constants are frozen dataclasses.
- **`os` patch:** patching `backup.os` is safe because `_validate_queue` only uses `listdir`.
- **Portability:** there is no real filesystem, timing or fd use, so there is no flakiness or portability concern on macOS or Linux.
- **`_ack` oracle:** the hand-built `_ack` is a deliberate independent oracle for canonical encoding.
- **Import-time construction:** module-level `Ledger` construction and `validate_command` will surface as collection errors rather than false passes, which is acceptable.

**CHANGES REQUESTED**
