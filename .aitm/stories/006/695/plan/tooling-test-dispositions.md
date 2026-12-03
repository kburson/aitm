# CI runtime test dispositions

Inspected on landed trunk `c51161f2c3c21b99e799a063553d75d6abdfa96c`. Applies to `tools/ci/tests/test_category_sweep.py` and `tools/ci/tests/test_ci_fast_story_shadow.py`. Scope includes both catalogued integrations and the nearby checks that preserve workflow assertions when the runtime calls move.

| Stable node or parameter group | Treatment | Assertion to preserve |
| --- | --- | --- |
| `test_product_shard_coverage_keeps_originals_and_excludes_other_shards` | Coverage.py CLI contract, #847 | Selected Python runs combine and JSON with one explicit input shard, exact report lines and branches, and the original raw files intact. |
| `test_product_uses_typed_pytest_and_keeps_exact_shard_receipts` | Fake workflow, #847 | Each selected shard gets its own collection, coverage input and report path, and contributes the exact receipt. |
| `test_product_shards_assign_exact_selection_and_keep_cli_separate`, `test_product_shard_receipt_preserves_phases_and_child_proofs` | Keep workflow unit tests | Keep node and CLI routing distinct, with all pytest phases and child facts preserved. |
| `test_signature_must_bind_exact_manifest_and_designated_issuer` | OpenSSH CLI contract, #849 | Verify exact signed bytes. Reject edited bytes and a different issuer using ephemeral local signatures. |
| `test_fast_path_only_accepts_regular_markdown_edits_and_additions`, `test_review_binds_all_exact_git_identities_and_digest`, `test_exact_outcomes_require_all_phases_and_required_children` | Keep workflow unit tests | Preserve scope, admission identity and digest binding, pytest phases and child evidence rules. |
| `test_checkout_refuses_case_alias_or_wrong_content` | Separate filesystem contract and fake comparison | Native materialization proves exact spelling and bytes on supported hosts. Fake archive facts exercise alias, digest and manifest comparisons. |
| `test_reconciliation_requires_exact_worker_and_run_binding` | Move worker/selection rules to fake custody; reuse native receipt boundary proof | Preserve refusal for absent/stale seals, wrong inventory, and exact acceptance after a valid seal. |
| `test_worker_preserves_default_sigint_in_the_service_process`, `test_supervisor_surfaces_real_child_failure` | Process adapter witness and fake supervisor policy | A real Python child gets the expected signal disposition and a reported exit status. Fake routing covers policy and error propagation. |
| `test_workspace_uses_private_platform_roots` (Linux/Darwin) | Separate provisioning workflow and native filesystem assertions | Fake host and runner select the expected root. Native private-directory proof checks mode and secure parent selection. |
| `test_partition_preserves_collection_order_and_empty_categories`, `test_inventory_drift_or_duplicate_refuses`, `test_failed_and_missing_pytest_reports_refuse`, `test_unexpected_skip_refuses_even_with_pytest_exit_zero` | Keep workflow unit tests | Retain order, exact coverage of collection, missing/doubled node refusal and skip policy. |
| `test_unit_floor_counts_both_unit_lanes_at_exact_boundary`, `test_unit_floor_classifies_exact_core_inventory`, `test_unit_floor_checks_usage_catalog_and_explicit_cli_smoke` | Keep control policy in unit tests | Preserve the boundary at 92%, rejection of duplicate or unclassified nodes, and the explicit Usage CLI smoke requirement. |

The remaining tooling source calls and checked-out source ownership are tracked in [the tooling audit](tooling-residual-triage.md). CI-inventory joins do not change the test thresholds, live qualification, or execution on hosts that lack the required native observer.
