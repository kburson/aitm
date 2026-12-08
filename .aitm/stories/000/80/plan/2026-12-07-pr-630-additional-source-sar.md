# Additional independent source review for PR #630

FAIL
PR #630
base: 2f947994fb551dc51e56af78c1642909a9c21411
head: 058ae27f268343704330b5278cd693a8760f6f55
merge: 2f29834ae8de60feee19a73ddf29e11b1188de9e
tree: d2db3b2128db563f05540d325c1c7614de53d5d9
ordered_parents: 2f947994fb551dc51e56af78c1642909a9c21411, 058ae27f268343704330b5278cd693a8760f6f55

The Dev-candidate helper binds the newest current-generation pre-push. Review qualification and closeout evidence still accept an older finished pass while a newer current-generation managed run is pending or has finished failed. That includes the order where the older run reaches `finished`/`passed` only after the newer run is already `prepared`.

Hosted evidence is bound to this candidate. `hosted.json` CI run `46465749199` and Core CI run `46465749427` both use head `058ae27f268343704330b5278cd693a8760f6f55` and conclusion `success`. `verifier.json` tests merge `2f29834ae8de60feee19a73ddf29e11b1188de9e`, tree `d2db3b2128db563f05540d325c1c7614de53d5d9`, run `46465749199` attempt 1, status `pass`. `live.json` matches those completed checks. Core collections moved from the admitted 1,357 unit / 117 integration to 1,373 unit / 117 integration, matching the 16 new unit cases. This does not cover the selector hole below.

`fold_attempt` in `packages/aitm-core/src/aitm_core/reducers/attempts.py` stores `executions` by first-seen `execution_id`. A later phase does `{**record.executions, fact.execution_id: (*history, fact)}`, so a late `finished` on an earlier id stays before a newer id. `prepared` / `admitted` / `started` require `clock_mode == "active"`; `finished` and `uncertain` do not. After promote, `test_c38` still has clock `active` until review activation, so a new pre-push can be recorded in Review before the effective review exists, and can finish afterward.

`_current_managed_capture` in `packages/aitm-core/src/aitm_core/verification/guards.py` walks `reversed(attempt.executions.values())` and requires that newest current-generation `core.verify.local-pre-push` row itself to be `finished`, `passed`, the same candidate, and applicable. A newer `prepared` run therefore blocks promote even when an older id finishes later. `tests/unit/test_c79.py` locks only this helper, on a hand-built dict.

`_executions` in `packages/aitm-core/src/aitm_core/reviews/activation.py` yields only `finished` + `passed` rows. `_capture` returns the first of those with an applicable manifest. A newer `prepared`, `started`, `admitted`, `uncertain`, or `finished`/`failed` row is omitted, so an older pass is returned. `_qualify_retained` uses that execution, then `candidate_admission_matches` compares `basis.candidate` and hosted PR/tested tree only. It never requires `current_execution.execution_id == admission.execution_id`. `candidate_guard` does not call `_current_managed_capture`. A pending newer run in the post-promote, pre-activation window still becomes an effective review and stops the clock.

`inspect_close_evidence` in `packages/aitm-core/src/aitm_core/evidence.py` accepts closeout when `any()` current-generation history is a finished pass whose proof is on the review, then checks only `admission.execution_id`'s last row. A newer pending or failed sibling stays eligible. The admission block also omits `hosted_tested`. Published `proof_refs` cite `capsule.execution_proof`, so the receipt can name a different pre-push than the admitted execution.

`signoff._sign` in `packages/aitm-core/src/aitm_core/signoff.py` fences `phase != "finished"` before `inspect_close_evidence`. A still-pending newer run is refused there. A newer run that then finishes `failed` has `phase == "finished"`, passes that fence, and closeout binds the older pass. `reconcile_evidence` exposes `CloseEvidence.proof` without that fence.

No test folds this history through `fold_attempt`, then through `_qualify_retained` or `inspect_close_evidence`. `test_c38` and `test_c42` cover one passing execution only.

REVIEW COMPLETE
