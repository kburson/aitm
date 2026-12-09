I'll re-review the revised #1099 plan against the prior PASS findings and the evidence in this workspace.

PASS

No material findings. The four prior gaps stay closed on this revision, and the only added edit is the bounded `tests/unit/test_c56.py` `CORE_TYPES` name for `core.verification.recovery-effective`.

1. Historical and current qualification stay separate calls. `read_recovery_effectiveness(..., subject, before_sequence)` returns `RecoveryVerificationEffect | RecoveryEffectHold` and does not take a live lease, target, or policy ref. `qualify_current_recovery_effectiveness(..., checked, binding)` returns `CurrentRecoveryVerificationEffect | RecoveryEffectHold`, and the positive wraps the frozen effect plus the fresh holder. Holds remain `proof-unavailable`, `proof-conflict`, and `newer-execution-holds`, with `publication-pending` and `live-authority-refused` only on the current path. `#1100` and `#1101` still name which call they use.

2. The production edit set stays closed. New code is `verification/recovery.py`. `execution/executor.py` stays unchanged. The recovery recheck stays in `AdmissionService._commit` and the verify-capture hook. Incumbent dispatch keeps the existing claim and pre-launch fence. The new `test_c56.py` change is limited to that one fact name and keeps the complete equality assertion.

3. The C55 split stays a field predicate on `attempt.recovery_generations[fact.generation]`. Absent means omit `recovery_authority_id` and keep ordinary/Spike rules. `authority.origin is None` keeps action `managed-verification` with a matching id and `managed-verification`. `authority.origin is not None` requires that id, the capability, retained typed consumption, active rerun, action `core.verify.local-pre-push`, and executor `core.managed-verification/v1`.

4. Closeout still names the synthetic-merge oracle and the Spike check. Fetch `refs/pull/PR/merge`, match the potential merge OID, require parent one = `refs/heads/codex/core-487-integration` and parent two = the reviewed head, and pin `MERGE^{tree}`. `tools/ci/verify_pr.py --repo kburson/aitm --pr PR --target codex/core-487-integration` must show the same base, head, tested commit, and tree. The pinned Spike acceptance check is `tests/integration/test_deliverable_verification.py::test_real_check_runs_under_current_branchless_spike_binding`, with the incumbent ordinary check `tests/unit/test_c35_workflow.py::test_captured_run`.
