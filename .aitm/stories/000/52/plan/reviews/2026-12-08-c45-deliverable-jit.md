PASS

No material findings. The five prior defects are closed by the revised plan.

1. Develop→Test dispatch is closed. `core.dev.deliverable-registered` is onExit only for Spike `dev → test`, is absent from `KIND_EXIT_RULES`, and is dispatched only to `evaluate_registration_guard`. `_spike_exit` and the legacy validate-first guard do not run on that edge. A structural check in `machine/transitions.py::_evaluate` rejects a missing slot or the legacy Review-candidate ID on that edge. Test entry needs no validation summary.

2. The producer contract is closed. `register_deliverable(binding, path, *, installation, ports) -> DeliverableRef` and `validate_deliverable(ref, checks, *, installation, binding, retry=False, ports) -> ValidationReceipt` are specified, with frozen `DeliverableRef`, `DeliverableCheck`, and `ValidationReceipt`. `checks` must equal the full `pin_deliverable_checks` tuple by order, ID, and verbatim command. The CLI builds that tuple from one installed observation. Refusals raise `DeliverableOperationError`.

3. Acceptance behavior is fixed in this plan. The native profile, guard IDs, format-only and managed walks, and the failed selected-lane case are specified. Nothing is left to a later JIT pin or to equivalent coverage.

4. The retained proof covers the artifact this walk creates. Both `test_spike_cli_walk` cases continue through `review pass`, `deliver --method archive`, and `signoff` on the bytes just registered. `test_spike_cli_failed_managed_check` and the three new unit files are named in the command list.

5. Shared-file authority is closed. Edits are limited to the built-in guard record, `transitions.py::_evaluate`, the two guard closures, and a private sync predicate called from `_sync`, `_ports`, `_retry_pending`, and the existing `_reconcile_sync` authorizer sites. Refusal is `deliverable-registration-immutable` and unverifiable bytes are `deliverable-registration-unavailable`. All seven listed blockers are accounted for as Closed Completed ancestors with named consumed interfaces.
