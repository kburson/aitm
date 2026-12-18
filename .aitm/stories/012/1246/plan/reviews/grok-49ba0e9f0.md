# #1246 · Grok 4.7 source review of 49ba0e9f0

Independent CLI review with grok-4.7-build. Session `01a28731-76ef-7893-9d8b-d24cb4b24cfb`. Request SHA-256 `b8747229fa911822c0723428366ae67823a77e3c5a2901284112fa43913cc172`.

REQUEST_CHANGES

1. `reconcile-housekeeping` drops its result. `read.py` assigns `reconciliation(...)` to `messages` and never prints or returns it, so preview, choices, defer warning, and readback text never reach the operator.

2. Pre-#1249 refusal is missing. `Decision.choices` offers `restore` for `blocked` whenever the session is enabled, valid, and writable. Nothing refuses managed restore/adopt, including blocker projection, before a verified #1249 handoff, and no fixture checks preview/defer-only even with operator credentials.

3. Drift receipts are never stored. `Decision.record` is not called from `decide`, `Operator`, audit, or the CLI. Baseline and decision receipts are not written under the story evidence directory, and defer does not retain an immutable pending receipt outside the terminal batch.

4. Ownership transfer is only fenced in `publish`. `AITM_MANAGED_BLOCKERS` does not cover close, reopen, dispatch, or queued retries, and `HandoffTests` does not exercise those paths. Managed targets can still be written during transfer outside `publish`.

5. `compare` does not distinguish declaration edits from provider projections, and it has no stale outcome. `test_housekeeping_drift.py` never covers stale, priority adoption, proof/status manufacture, unattended audit with no business writes, or a changed approval. `audit.warnings` also omits `pending`, so an expected in-flight effect is reported as `unverified` and blocked.

6. Live reads do not meet the wire contract. `rest` and `list_project_fields` wrap every failure, including non-200, in `except Exception: raise Hold(...) from None`, so missing permission is not a distinct result and is untested. The diff does not use an unchanged REST wire sample or assert that concatenated pages preserve `options[].name.raw`.
