PASS

No material findings. The four prior gaps are closed by the revised contract:

1. Historical and current qualification are separate calls. `read_recovery_effectiveness(..., subject, before_sequence)` returns `RecoveryVerificationEffect | RecoveryEffectHold` and does not take a live lease, target, or policy ref. `qualify_current_recovery_effectiveness(..., checked, binding)` returns `CurrentRecoveryVerificationEffect | RecoveryEffectHold`, and the positive wraps the frozen effect plus the fresh holder. Holds are named: `proof-unavailable`, `proof-conflict`, `newer-execution-holds`, and on the current path also `publication-pending` and `live-authority-refused`. `#1100` and `#1101` each name which call they use.

2. The edit set is closed. New code is `verification/recovery.py`. `execution/executor.py` stays unchanged. The recovery recheck is in `AdmissionService._commit` and the verify-capture hook. Incumbent dispatch keeps the existing claim and pre-launch fence.

3. The C55 split is a field predicate on `attempt.recovery_generations[fact.generation]`. Absent means omit `recovery_authority_id` and keep ordinary/Spike rules. `authority.origin is None` keeps action `managed-verification` with a matching id and `managed-verification`. `authority.origin is not None` requires that id, the capability, retained typed consumption, active rerun, action `core.verify.local-pre-push`, and executor `core.managed-verification/v1`.

4. Closeout names the synthetic-merge oracle and the Spike check. Fetch `refs/pull/PR/merge`, match the potential merge OID, require parent one = `refs/heads/codex/core-487-integration` and parent two = the reviewed head, and pin `MERGE^{tree}`. `tools/ci/verify_pr.py --repo kburson/aitm --pr PR --target codex/core-487-integration` must show the same base, head, tested commit, and tree. The pinned Spike acceptance check is `tests/integration/test_deliverable_verification.py::test_real_check_runs_under_current_branchless_spike_binding`, with the incumbent ordinary check `tests/unit/test_c35_workflow.py::test_captured_run`.
