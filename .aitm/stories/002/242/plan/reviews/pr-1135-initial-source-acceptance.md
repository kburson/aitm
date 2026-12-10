# Independent source acceptance for #242

Grok 4.7 read-only review completed by `2026-12-10T09:23:58Z` in provider session `01a25f40-a5af-7b03-83f2-6c00087889ec`.

Tested merge `7478ac1f1228dececba922d640388cc903d3ae81` and tree `8cc8b6c6faef8ae3e9245705b8b56f8dbdda0e21`. [Trusted CI verification](../pr-1135-initial-verifier.json) · [Core results](../pr-1135-initial-core.json)

I'll review PR #1135 against the accepted JIT, Core selection, and the exact patch, using only read-only file access.

**PASS**

Reviewed tree: `8cc8b6c6faef8ae3e9245705b8b56f8dbdda0e21` (tested merge `7478ac1f1228dececba922d640388cc903d3ae81`, head `1fce985d7a6fbec50bb96fa6abeaf4bd6de4c8d1`, base `7559a8931eecc4d82207deb5a6dea1a4bea60ed2`). The worktree is that head. The review used the exact patch and the authenticated verifier and Core selection. No material findings.

The eight version-1 routes are `core.managed.pr.push`, `refresh-source`, `refresh-target`, `ready`, `retarget`, `merge`, `reconcile`, and `observe`, spelled `managed pr-*`, with handlers in `aitm_core.cli.managed_pr` and the existing C87 registry, schemas, and dispatcher. `ScopedArguments` and the C87 argument models are unchanged. `PrArguments` adds the required binding and generation. `cli/catalog.py` still mounts every managed command, including these eight, on `aitm_core.cli.managed_lifecycle`.

`managed_lifecycle._resolve` refuses a PR call unless the access story, session, capability, version, operation id, binding, and generation match the arguments. Effect handlers accept only the matching `GovernedPr*Invocation`, C88 route type, pull request, incarnation, repository, operation id, and exact head, tree, or destination. They call `GovernedPrService.run`, `refresh_target`, `observe_pr`, or `reconcile`. There is no generic host client. Recovery rereads the retained journal blob, checks the digest, `GovernedIntent`, and incarnation, then reconciles that original intent. The result operation id is that original id.

Local, publication, and recovery mappings follow the accepted table for admitted, blocked, unavailable, prepared, pending, held, unsupported, verified, delivery verified, pending, refused, conflict, and historical, and for refresh retained, rework, unchanged, and unavailable. Contradictory success evidence raises `ValueError`, which the dispatcher reports as `integrity-error` with no detail. Observation keeps an authorized empty projection distinct from a missing scope, and it attaches structured findings with projection `pending` without a comment write.

`test_c89.py::test_installed_managed_pr_routes_keep_scope_and_exact_recovery` drives `build_cli` and `dispatch_managed` through the real `GovernedPrService`, ordered authority, and C41 merge intent. The host, CI, and current-view grants are the allowed doubles. The C88 fixture change only extracts `build_governed_boundary` and passes findings through the existing review helper. The C67 path set adds these eight routes and still requires the managed-lifecycle adapter. Core selection includes that witness, the C88 advance test, and the installed C01 and CLI-surface tests.
