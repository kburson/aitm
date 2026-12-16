[14:47:13]
VERDICT: FAIL

This is a source-reading review only. I ran nothing, and the green CI list is not evidence for the defect below.

## Material blocker: disposition is checked after the irrevocable send

`reconcile.py` `dispositions()` is called twice with different semantics:

- **Pre-send** (`close.prepare`, `pending=True`): for every non-money, non-token basis, `reasons` is rebuilt from `timing_gaps` (plus `effort_gaps` for agent-ms and ratio bases). With no journal gaps, CI, tool, review, board, post_merge, approval and the like all show `pending_ack`, and `require(basis in accept_gaps)` is never evaluated.
- **Seal** (`service._seal`, `pending=False`): reasons come from the measures. A basis with no observations gets `unobserved`, and CI, tool and review get `missing_evidence` from `reduce.emit`. `stale_checkpoint` is also added after the ack and degrades every verified measure. Each of these hits `require(basis in binding.accept_gaps, "undisposed_gap")`.

**Failure example.** An operator authorizes a `Binding` whose `accept_gaps` covers only what the preview flagged (billed, estimated and token bases) for a delivery with no approvals. Reconcile sends and the ack arrives. `_seal` then raises `ValueError` for `approval`/`unobserved`. `advance` converts that to `Outcome("held", "invalid_receipt_or_evidence")`. The notification has already been delivered, the clock stays unsealed, and no recovery exists. `recover()` requires `json.loads(frozen)["policy"] == digest(b.pin)`, so a corrected binding fails with `intent_mismatch`. `Store.save_intent` also has a unique slot per project, root, story and cycle, so the intent cannot be replaced.

This violates design E ("Require explicit disposition before declaring delivery"; "Report the delivery fact and measurement gap separately") and the story criterion that the report seals once and replays safely.

**Why tests miss it.** Every test uses `accept_gaps=tuple(Basis)`. The single negative test (`test_independent_expected_release_gap_requires_pre_send_disposition`) removes only `EFFORT` and exercises the pre-send path.

**Fix.**
- Compute the preview from the same projection `_seal` will use, using a provisional ack, so every basis that can become partial or unobserved is dispositioned before send.
- Alternatively, make `_seal` never raise after a send. Publish the report with explicit `undisposed` reasons and allow a linked superseding report under a re-authorized binding.
- Add a test with narrow `accept_gaps` and a no-approval delivery, asserting the preview and the sealed result agree.

## Related defect: timing gaps degrade verified money and tokens

In `reconcile.projection`, `_amounts(..., gaps | extra)` seeds every usage measure's `reasons` with timing and effort gaps. `_seal` then strips `verified` from every measure, including `amounts`, whenever `prepared["gaps"]` is non-empty. An independently authenticated, complete billed amount therefore becomes partial because one journal producer lacks a terminal checkpoint.

That contradicts E ("Preserve independent valid dimensions") and the independence of money from timing. Usage coverage should depend on the usage inventory, receipts and attribution evidence, not on unrelated timing gaps. The existing test only covers the opposite direction (missing prices leave timing intact).

## Related concern: unrecoverable pre-send holds

`_before_send` requires `_preflight() == frozen` byte-for-byte. Any other journal fact, price correction or checkpoint movement between intent and send yields `preflight_changed`, which holds permanently for that key. The "held" state has no owner or route, contrary to the recovery requirement. The same dead end applies to a policy revision after intent. Either allow a re-freeze only when no notification fact or receipt exists, or only tolerate benign growth through `_check_prefix`, as the notification-note path already does.

## Test adequacy against story criteria

- **Post-merge rerun after issue closure:** no positive test. `ready()` places `issue_close` before verification, and the only post-ack case is a held negative. There is no case with a rerun operation after `issue_close` and before verification, listed in the binding and passing.
- **Fakes:** `Host` is the authority, journal, observer and sender in one object, and it adds every fact it creates to the authorized set. Independence is exercised only in the few tests that override `terminal` or `checkpoint`.
- **Effort and clock values:** assertions use a single worker (`effort == 8` ms). Close-time effort and clock behaviour is mostly delegated to #1201, 1203 and 1205 tests, which is appropriate scope-wise.

## Python 3.13 and Pydantic 2 checks (no bug follows from these)

- `m.basis != "concurrency"`: `Basis` is a `StrEnum`, so the comparison is valid.
- `usage: Callable = Usage` as a frozen-dataclass default is fine, because a class is hashable.
- `pydantic.ValidationError` subclasses `ValueError`, so `except ValueError` in `advance` and `reconcile` does catch `Measure` validation failures. That is why the post-send failure above becomes `held` rather than propagating.
- `TimeoutError` is an `OSError`, so the lost-response path maps to `pending`.
- `with self.db:` plus explicit `BEGIN IMMEDIATE` is valid under legacy sqlite3 isolation.
- Strict-mode tuples and revalidation of `model_copy` instances behave as the tests assume.

## Verified as correct

- Core does not import Usage, and the unsupported-observer CLI path returns `unsupported_timing`.
- Receipts are checked against route, operation, payload digest, attempt, and ordering (`verified < note < ack`, ack causally after note).
- Lookup-before-send, and a stored receipt compared with the re-read one.
- Predecessor compare-and-swap on seal.
- `owns_v1` is fail-closed on both apply and rollback.

## Optional improvements

- **Disposition owner and recovery:** `owner` is always `integration_owner` and `recovery` is one of two fixed strings. Per-dimension ownership is closer to the design.
- **Usage fetch errors:** swallowing `OSError`/`ValueError` in `_with_usage` conflates "provider failed" with "unsupported" in the reasons.
- **Reverted corrections:** `UNIQUE(manifest)` permanently blocks reverting a wrong correction. Consider allowing it as a new revision.
- **Older exports after a tree change:** `Service.export` rejects earlier-tree pins, which weakens "retain earlier pins" after a membership revision.
- **Racing recoveries:** with no local send lease, correctness rests entirely on host idempotency. Document it or add a lease.
- **Existing writers:** confirm that no existing `BoardWriter` outside the diff now fails closed for lack of `owns_v1`.
