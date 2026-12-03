# CI incident test disposition

Exact inspected source `66d1d8922a457724ee88298c51fdd8639d497a70`. All 15 stable nodes in `tools/ci/tests/test_ci_incident.py` currently run in the local integration category. Their incident facts are synthetic. The tests currently exercise a real SQLite file even when the behavior under test depends only on the AITM decision. Only the policy-specific successors below should use fake-backed tests.

| Current stable node | Disposition | Required surviving assertion |
| --- | --- | --- |
| `test_readback_failure_is_retained_until_confirmed` | Fake storage and decision | Refuse unverified input without opening an incident, then preserve confirmed failure. |
| `test_restart_after_write_and_before_acknowledgment` | Separate adapter proof from fake policy | Native sink publishes exact bytes and can verify the same stored digest after reopening. Fake incident state proves restart preserves pending acknowledgment and does not redeliver acknowledged content. |
| `test_same_attempt_preserves_all_failures_without_duplicate_warning` | Fake storage and sink | Union known failures, retain one warning key and suppress duplicate decisions. |
| `test_newer_pending_revokes_nomination_and_rejects_old_green` | Fake storage | New version revokes nomination and rejects stale resolution or nomination version. |
| `test_competing_nominations_keep_exactly_one` | Separate adapter proof from fake policy | Native SQLite transaction serializes two writers and preserves rollback, reopen and exact committed state. Fake state proves a stale nomination version cannot authorize a second repairer. |
| `test_shadow_cannot_enter_live_store` | Fake storage | Refuse mismatched provenance for observations and for a store reopened under an incompatible provenance. |
| `test_repeated_pending_does_not_change_incident_version` | Fake storage | Duplicate pending decision preserves state and version bytes. |
| `test_incorrect_delivery_ack_remains_pending` | Fake storage and sink | Wrong acknowledgment digest keeps the warning pending. |
| `test_verified_pending_target_without_a_run_revokes_nomination` | Fake storage | A verified pending target without a run revokes nomination and rejects the older result. |
| `test_stale_failures_are_retained_without_reopening_incident` | Fake storage | Preserve the stale failure attempt without reopening the resolved incident. |
| `test_bound_sink_revalidates_and_has_separate_provenance` | Separate adapter proof from fake policy | Native sink refuses unsafe or missing files, republishes exact content, and verifies digest. Fake policy preserves the bound operator surface and distinct live/shadow namespaces. |
| `test_flush_only_current_warning_with_explicit_prior_failure` | Fake storage and sink | Flush only the current warning and render the exact retained prior failure summary. |
| `test_existing_public_directory_is_rejected` | Native filesystem boundary | Select DirectorySink directly, refuse public or foreign storage and make no output. |
| `test_exact_failure_observation_keeps_original_authenticated_job` | Fake storage | Keep the exact original authenticated job mapping and both observations when weaker evidence arrives. |
| `test_inherited_failure_now_current_refreshes_exact_warning` | Fake storage and sink | Redraw the existing warning with exact current and inherited failure information. |

The two native contracts are the selected SQLite transaction boundary and the selected DirectorySink filesystem boundary. Keep product warning selection and provenance in deterministic fakes. Preserve the stable IDs or record the exact successor for each material assertion before moving categories. #839 owns the SQLite transaction boundary. #830 records DirectorySink ownership. The wider incident policy migration remains part of #695.
