**Verdict: ACCEPT.** 2026-12-28. Head `19986c1ed50bb8c3f3fe217f0654d2958fb6b8da`, tree `2a4999c8c80a99f10338516c53819d37dae30c92`, base `85d27e75b21e2d9699ecb0638f89b1a813a40bdc`.

**B1.** The dispute stands. `Traversal.seal` applies the batch, checks drift, calls `finish`, and then serializes the record from `self.batch.audit`. `Terminal.finish` calls `SignoffBatch.finish`, which writes `issue` and `status` before it returns. `test_signoff_batch_checks_children_before_writes_and_verifies_results` stubs that `finish` and requires `actual`, `issue`, and `status` in the sealed record. Installed receipts for 900002 and 900001 both contain `actual`, `actual-coverage`, `cost`, `disposition`, `issue`, and `status`.

**B2.** Fixed. With `close.batch` set, `Native.authenticate` and `Native.observe` use the snapshot from `resolve`. Otherwise both re-read `facts()`. `test_signoff_and_unmounted_refusal` replaces `facts` after resolve on a non-batch signoff and requires authentication to fail and `observe` to return the new value.

**B3.** Fixed. `Session.send` passes `before_write` as `gate` on the existing primary request. That callback re-checks the mount and `matches()` against a live `local.resolve()`: store, destination, policy source, workflow digest, and revision. `test_batch_refuses_changed_policy_before_send` changes the revision and requires `Hold` before a send. The claimed per-field receipt path stays off when a batch is bound, and signoff requires an empty schedule `effects` list.

**Blocking findings: none.**

Planning writes nothing. Missing or stale child evidence returns `blocked` with no `apply`. A rejected readback raises `Hold` inside `seal` before a manifest exists. The pending file is stored under the workspace state directory before any field send. A restarted `apply` sends only fields still equal to the saved before-image and different from the target. A repeated `finish` sends nothing further. `published()` runs only after `PublicationOutcome.VERIFIED` and `LocalOutcome.COMPLETED`. The audit blob is one `BlobWrite` on the ordinary close. The delivery fence allows it when its sha256 equals `receipt.housekeeping`. `retained` reads that close commit, and aggregate verification adds the blob when the manifest contains `changes`.

The 80s and 59s timings and commits `41fdc230` and `afed32a2` are for installation `45988237`. Head `19986c1e` re-verified those artifacts, including native aggregate verification. The later snapshot, send-gate, and aggregate write-set changes match that evidence, and the reported CI run is green.

**Optional**

- The restart test covers three fields on `SignoffBatch` directly. The Core seal test stubs `finish`. One seal through the real batch would lock all six audit entries together.
- The policy test uses a fake `request` that calls `gate` itself. A later change that dropped `gate` inside `Connection._call` would leave that test green.
- The acceptance run’s first parent promotion reported missing or mismatched evidence; an unchanged retry succeeded, cause still open. That transition is outside this diff. Parent signoff still refused omitted and stale child evidence before any parent write.

END-1477
