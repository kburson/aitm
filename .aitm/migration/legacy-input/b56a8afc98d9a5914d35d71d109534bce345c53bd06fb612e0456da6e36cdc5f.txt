**Verdict: REVISE**
**Date: 2026-12-28**

Base `85d27e75b21e2d9699ecb0638f89b1a813a40bdc`, head `eefc8a5f3184b888149f6357fcec4cede432e48c`, tree `f3af000e920be0f2dbacbd9f5c8b2c68da22e7f3`.

Static review of the supplied diff and supporting sources. The reported install run and CI links were not re-executed.

The batch path matches the signoff scope in structure. Configured GitHub signoff with an empty effect list plans the fourteen checks, writes only missing values among `actual`, `actual-coverage`, `disposition`, and `cost`, readbacks those targets, and puts one housekeeping manifest in the ordinary close writes. The workspace file keeps the field before-image until publication is verified. A rejected field readback raises `Hold` before closure. Missing and stale child evidence block in `Traversal.run` before `apply`. The fence admits that manifest only when its bytes hash to `receipt.housekeeping`. No activation or migration edits are in the diff.

## Blocking findings

### B1. The published audit drops issue closure and status

`Traversal.seal` in `packages/aitm-core/src/aitm_core/housekeeping/routes.py` calls `_apply_batch()`, then builds `record` and sets `BlobWrite.content` to `encode(record)` with `changes=self.batch.audit`. `_apply_batch` only calls `SignoffBatch.apply`. `SignoffBatch.finish` in `packages/aitm-github/src/aitm_github/signoff_batch.py` is the only writer of `audit["issue"]` and `audit["status"]`, and `Terminal.finish` in `packages/aitm-github/src/aitm_github/adoption.py` is what calls it. `signoff._sign` commits `traversal.manifest` as those already encoded bytes.

`apply` records the four project fields. `finish` then records issue `OPEN` → `COMPLETED` and status `previous` → `terminal`. `encode` has already copied `batch.audit`. Later mutation of that dict does not change the blob. The inline `audit()` call only gates the projection action. Its result is not written into the manifest.

Repro: seal a batch traversal, then call `Terminal.finish` (the order required by the install trace: after two field writes the issue is still open, and the projection gate requires a closed issue and a terminal status). Decode `traversal.manifest.content`. `changes` contains the four fields and has no `issue` or `status` original, final value, or outcome. `test_signoff_batch_checks_children_before_writes_and_verifies_results` seals a batch with no `finish` method and expects `changes` to equal that pre-finish audit, so the suite stays green. The install check counted six provider writes and one commit. It can pass with those two transitions absent from the document.

That misses the signoff record: one audit commit carrying original values, final values, and outcomes for the signoff. Withdraw this if the unchanged comparison loop calls `ports.housekeeping.finish()` before `encode` returns and the 900002 manifest contains `changes.issue` and `changes.status`. The diff shows no such call.

### B2. Native freshness was removed for every session

In `packages/aitm-github/src/aitm_github/connection_session.py`, `Native.authenticate` now returns the snapshot receipt check alone. It used to also require `self.facts()["accepted"] == self.accepted`. `Native.observe` now returns `self.snapshot["observed"]` taken in `resolve`. It used to call `facts()` on each read. `Session` builds this `Native` for `signoff` and for `audit`. The batch flag does not guard either change.

Repro: resolve an audit session, change the live accepted facts, and authenticate a receipt built from the original snapshot. `authenticate` returns true. The previous conjunction returned false. `observe` on a native field returns the pre-change snapshot as well.

The approved scope applies the new write path only to configured GitHub signoff. Audit, and signoff without a batch, lose the live accepted-facts check.

### B3. The signoff send gate skips installation and policy identity

`Session.authenticated` in `connection_session.py` returns true when `close.batch` is set, after `route.active()`. `matches` is not called. The skipped predicates are installation store, destination, policy source, workflow digest, and policy revision. `Connection.installation` caches one anchor so `resolve()` stays single-shot. `authenticated` never reads that cache.

Repro: mount a signoff session whose close host has a batch. Advance the live policy revision, or any other identity `local.resolve()` would now return. `SignoffBatch.send` calls `require_mounted`, which calls `authenticated`, which returns true, and the GraphQL write proceeds. The previous method returned `matches(...)` and refused that write.

## Optional advice

- Store the observed issue state and status in the pending file at first `refresh`, and publish those originals. `finish` always records issue `before` as `"OPEN"` and status `result` as `"updated"`.
- Add tests that fail on B1–B3: manifest `changes` after `apply` and `finish` includes all six outcomes plus actor and time; audit-mode `authenticate` and `observe` see a post-resolve fact change; `authenticated` refuses a policy-revision change; a schedule with effects is refused; a field whose current value is neither the saved before-image nor the target raises `Hold` and leaves the issue open.
- `test_epic_signoff_uses_aggregate_evidence_without_an_attempt` in batch mode uses `fields=()` and pre-seeds `issue-closed` and `board-terminal` as true, so `apply({})` and `audit()` run against an already terminal board.
- `delivery_fence._closeout` still accepts a housekeeping digest when the manifest path is absent. Requiring the blob when the manifest contains `changes` would pin the new transaction shape.
- The reported first parent promotion failed on missing or mismatched evidence, and an unchanged retry succeeded. That cause is still open. It sits outside this diff and remains a gap in the acceptance trace.

END-1477
