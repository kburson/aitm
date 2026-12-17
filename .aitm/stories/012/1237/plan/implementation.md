# #1237 · Housekeeping guards implementation plan

> For implementation use the executing-plans skill task by task. Check off each step after verification.

**Goal** — Make each of the [fourteen checks](../design/housekeeping.md) independently selectable and require all fourteen in a fresh default Done profile.

**Architecture** — Bind pure decisions to existing guard slots. Reconcile only selected effects in durable prerequisite operations before terminal CAS. Keep the aggregate source reader a consumer of real committed evidence.

**Stack** — Existing Python workspace, Pydantic, TOML, Core store, GitHub adapter, pytest. Source baseline `34bfe4994817853fdcf930a6446b506b505dee48`.

## Global constraints

- Keep .aitm.toml → workflow.file → aitm-workflow.toml (aitm.workflow/v1).
- No #1238 dependency, new config file, automatic issue edits, backfill or rollout.
- No external effects during evaluation, replay or dry run. Local mode works disconnected.
- Start with isolated unit tests and injected fakes. Limit integration to external interfaces and keep integration at or below 8% of automation.
- Paths relative to packages/aitm-core/src/aitm_core unless stated. C and G below name packages/aitm-core and packages/aitm-github from repository root. Set `C=packages/aitm-core` and `G=packages/aitm-github`. For each step run the indicated tests before production edits and require a behavioral failure or missing new symbol. Rerun to green and commit only listed changes. Keep defaults inactive until wiring is complete.

## Review focus

- Exit readback before entry writes must fail loading (1).
- Missing cost and genuine zero must remain distinguishable (2).
- A crash after success must never duplicate a write (3–4).
- A renamed terminal and a reopened child must invalidate stale aggregate assumptions (5).
- External Done with no native proof must produce actionable drift (6).

## 1 · Compile selected slots

- [ ] Add C/tests/unit/test_housekeeping_profile.py. Run `uv run pytest "$C/tests/unit/test_housekeeping_profile.py" -q`. Assert exact ordered tuple from the spec, version 1, both placements, duplicate and illegal slot rejection (verify-size on edge.guards must fail validation), cross-edge ordering refusal, and valid repetition before Dev and at Done.
- [ ] In new machine/housekeeping.py define immutable descriptors (ID, owned target family or None, evaluator key) and ordered HOUSEKEEPING tuple. Register CapabilitySlots in machine/guards.py through machine/slots.py. Explicitly reject IDs in edge.guards even though validated as onExit, edge.prepare and state.action. Test valid-but-unavailable versus removed. Validate each reachable traversal in machine/obligations.py using machine/profile.py destinations including reopen. Keep legacy obligation failures intact.
- [ ] Rerun with C/tests/unit/test_c90_profile.py and test_c91.py. Commit registry and validation.

## 2 · Derive immutable evidence and decisions

- [ ] Add C/tests/unit/test_housekeeping_rules.py. Run `uv run pytest "$C/tests/unit/test_housekeeping_rules.py" -q`. Parameterize every spec row with valid, mismatched and unavailable evidence. Assert ID, field, expected, observed, repair and status. Spy on reads and writes with each sibling absent. In a shared multi-story batch assert unique receipt accounting and separate outcomes when one member fails. Reject hosted proof supplied only locally. Include wrong tree, PR-free disposition, stale estimate, wrong unit, overlapping intervals [0,3600] and [1800,5400] → 1.5 h, reconstructed Verified refusal, ambiguous option, cost None versus 0, duplicate shared receipt, stale signer, empty lessons and missing child receipt.
- [ ] Add housekeeping/{__init__,model,rules,timing,cost,graph}.py. Define frozen Scope (spec pins), Target (authority, object, field), Observation (typed value, version, completeness), Delta (target, prior, desired), Result (GuardDecision, comparisons, proposed deltas, evidence refs and exception). Implement `evaluate(call: GuardCall, facts: Facts) -> Result` by descriptor lookup. Facts exposes only selected immutable inputs. Use estimates.py, metrics/intervals.py, metrics/shared.py, epic_cost.py, aggregation.py and relationships.py for accepted bases. Compute expectations without invoking sibling evaluators. For child verification traverse with a visited stack and memoize by child, cycle and policy. Readback expands mapped targets plus prior traversal writes.
- [ ] Rerun unit file. Commit rules and examples including actor token columns, training exclusion, nested epics and independent paired checks.

## 3 · Make reconciliation resumable

- [ ] Add C/tests/unit/test_housekeeping_operations.py. Run `uv run pytest "$C/tests/unit/test_housekeeping_operations.py" -q`. Inject versioned port, clock, crash points and competing writers. Assert zero sends for match, dry run and replay, one send across lost reply and retry, no resend on ambiguous absence, partial dependent success retained, drift injected between individual confirmation and independent readback detected, explicit unknown permission cannot waive unconfirmed send, changed basis held, no terminal event on failed confirmation.
- [ ] Add providers/housekeeping.py with `observe(scope: Scope, target: Target) -> Observation` and `apply(scope: Scope, delta: Delta, key: str) -> None`, plus trusted policy and evidence readers. Inject via services.py ServicePorts. Add housekeeping/operations.py with `reconcile(intent: Intent, ports: ServicePorts, *, preview: bool) -> Report`. Intent binds Scope, ordered slots and authorized inputs. Report carries ordered Results, read expectations and retained evidence digests. Persist pending → claimed → confirmed per target through store/backend.py prerequisite transactions with deterministic keys and CAS. Never send before durable claim. On resume reobserve, revalidate pins and distinguish consumed claim from proven non-send. Persist conflict and repair instructions. Separate the journal head from the pinned business inputs so own writes do not invalidate the attempt.
- [ ] Add local implementation in providers/local.py backed by installation-scoped durable projections, native relationships and accepted local evidence. Test process restart, disconnected PR-free completion and refusal of missing evidence. Rerun and commit.

## 4 · Qualify adapter effects

- [ ] Add G/tests/test_housekeeping.py and run `uv run pytest "$G/tests/test_housekeeping.py" -q`. Drive real adapter against controlled transport with two pages, swapped item, denied scope, malformed values, stale version, timeout after application, ten native refs with twelve ledger PRs, one missing overflow child and unrelated blocker. Assert exact request targets, no unrelated writes and complete fresh reads.
- [ ] Implement port in G/src/aitm_github/housekeeping.py using host.py, backlog.py and project.py. Validate actor, repository, issue, project, item, field IDs/types and options for selected targets only. Paginate native links and dependency sets. Parse issue table read-only. Route authorized sends through Host._effect with durable claim and target-specific preconditions. Never claim twice. For unsupported link or unsafe field replacement return manual repair and verify after operator correction. Keep provider vocabulary out of Core.
- [ ] Rerun alongside G/tests/test_projection.py and test_backlog.py. Commit adapter and capability tests.

## 5 · Enforce every transition path

- [ ] Add C/tests/unit/test_housekeeping_routes.py. Run `uv run pytest "$C/tests/unit/test_housekeeping_routes.py" -q`. Trace leaf, epic, spike, disposal, recovery and reopen. Remove the selected registration on each route and assert unavailable before effects, even if validation.valid. Test authored but uncommitted retro and current signing request succeed while previous-cycle retro fails. Check old exit and new entry cycle on reopen. Count exactly one dependent mutation with queued projection active. Assert no future parent read before commit, successful read_aggregate_close and verify_aggregate_close_request with unchanged event shape, missing or swapped manifest rejection, disposal without sibling effects, recovery checkpoint replay with no added guard reads, retry cutoff stable, stale child or final drift prevents CAS, renamed terminal works, failed publication resumes once and reopen restores only applicable blockers.
- [ ] Bind RetroInput bytes, digest and authenticated signing request directly into Facts, never substitute prior stored artifacts. Assemble Intent in signoff.py after _aggregate_close or inspect_close_evidence and authenticated retro input. Add housekeeping/basis.py for pre-terminal input qualification, independent of metrics/service.py Service._proof. Bind endpoint and aggregate children to immutable retained evidence. In delivery/source_inventory.py and delivery/aggregate_source.py resolve actual terminal identity from pinned workflow and terminal flag, preserving historical validation. Compare post-commit receipt to retained basis in metrics/service.py before acknowledgement.
- [ ] Use one ordered slot walker in signoff.py _guards and machine/transitions.py _facts. Wire cli/lifecycle.py and cli/explanation.py to shared lookup. Keep legacy validation.valid behavior but require every selected housekeeping registration available before any send. Build new Facts for each slot only after prior confirmations, including a separate live readback. Keep proposals in Result outside GuardDecision. Run prerequisites outside pure evaluation, then feed fresh observations through existing GuardCall paths. Preserve queued actions in machine/actions.py but exclude dependent fields owned by update-blocked from their payload and verify the action cannot double-apply them. Integrate dispositions.py dispose, recovery.py _reopen_operation and recovery_terminal.py with the same selected checks and prior projection reconciliation. Preserve checkpoint authority, action scopes and exact event schemas. Seal the manifest via a prerequisite RelatedWriteSet at the story's housekeeping/<transition-id>.json with absent-path and story-stream preconditions. Enforce strict snapshot identity in store/backend.py and store/git_backend.py, including publication conflict handling in store/publication.py. Keep housekeeping out of the close batch, Operation.guards and terminal writes. Test exact reconstruction with all fourteen enabled. Add parent manifest verification to delivery/recovery.py, recovery_terminal.py, signoff.py replay and delivery/aggregate_source.py. Pin build_report to the same cutoff at creation and reconstruction. Revalidate before transaction, fail closed on missing manifest or changed proof.
- [ ] Rerun with C/tests/unit/test_recovery_terminal.py and test_local_completion.py. Commit orchestration only after positive end-to-end fake-port traces and each refusal pass.

## 6 · Ship defaults and prove adoption

- [ ] Add C/tests/unit/test_housekeeping_defaults.py and extend C/tests/integration/test_core_walk.py. Run `uv run pytest "$C/tests/unit/test_housekeeping_defaults.py" "$C/tests/integration/test_core_walk.py" -q`. Assert source exit retains core.closeout.complete and Done onEnter equals (HOSTED_DELIVERY.terminal_guard, *(row.id for row in HOUSEKEEPING)). Prove omitted workflow succeeds with explicit review policy, exact committed bytes reload on activation, custom profile stays byte-identical on load, upgrade and reconfiguration without explicit replacement. Parameterize loaded full, each alone, each removed, empty, reversed valid groups, each on review exit and one failing guard removed. Assert ordered calls, unchanged actions/exits, zero disabled reads and independent update confirmation without readback.
- [ ] Add setup/defaults.py with production workflow bytes based on the qualified walk graph and applicable delivery contract. Resolve absent new-install workflow before setup/init.py _allocate, keep its strict resolved-input check and require ProfileValidation.available. Wire proposal and cli/setup.py omission handling. Preserve existing explicit profile route. Verify installed wheel in clean local and controlled hosted setups.
- [ ] Extend G/tests/test_housekeeping.py with controlled round trip through actual adapter and stateful provider boundary. Check every field, link and dependent before and after forced timeout, recovery and second no-op. Separately replay sanitized #1199 external observations for all thirteen items, assert three missing targets per item, 29.3192 Partial and training exclusion after manual repair. No live project writes.
- [ ] Add docs/learn/housekeeping.md and link from docs/learn/core-cli-walk.md. Include exact default lists, custom adoption diff, placement errors, operator checklist, manual drift audit, uncertain send recovery and a sample descriptor with evaluator and tests requiring no dispatcher edits.
- [ ] Rerun focused tests then `uv run pytest "$C/tests" "$G/tests" -q`. Require passing suites, installed profile evidence, per-target round-trip receipts and unchanged custom fixtures. Commit defaults, docs and qualification together.

## Refinement estimate

Allow 14 implementation agent-hours across tasks 1–6 (1, 3, 3, 2, 3, 2). This revises the preliminary six-hour assumption for planning only. Reassess after adapter capability tests. Excludes independent reviews and provider access delays.
