# #1442 · C1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL after separate implementation authorization only: use superpowers:executing-plans to implement this plan task-by-task.

**Goal** — Remove the three unnecessary dependencies on the managed forwarding module while preserving workflow behavior.

**Architecture** — Source the existing tuple from its defining module. Keep the two deferred imports inside their functions. Preserve the forwarding API for all other consumers.

**Tech Stack** — Python 3.13.9, uv 0.10.6, pytest 9.2.0, Git and the existing private offline fixtures.

**Spec** — [C1 design](../design/c1.md) and [Phase 3 contract and matrix](../../1440/plan/cleanup.md#phase-3--implement-and-verify-approved-aitm-cleanup-changes).

## Global Constraints

**Planning only.** Kendrick approved C1 design and patch planning. Stop after peer review. Every checkbox below is future work. Separate written authorization for the exact implementation and tests is required. No product branch, edits, tests added, PR or delivery under this approval. A future permission to edit alone does not confer merge authority. Require explicit delivery authority before a merge.

Trunk 6fb3d9018b1bfb27c32b715683b2fd0d11de1340. Planning intake 997e01a535b24da4326460aee1d642be17f131c8. Accepted audit 9c449fa55752f0e973965fb79186aa7fa005a501, tree 756d0d737c9b63ae4486f4f58bd19845486d8e83. [Candidates](../../1441/plan/audit/candidates.md) SHA-256 5ca85dbe2ef62488bd49f759fb48facfad31bb7ebd18fda52d23e3ae83f832fe.

One reversible slice. C1 only. C2 excluded, C3 and C4 retained. No package, public API, policy, generated output, history or authority changes. Follow the [audit reproduction procedure](../../1441/plan/audit/README.md) on both revisions in separate disposable environments. No live providers, operator credentials, bypass flags or new integration tests. Integration share must remain at or below 8%.

## Review Focus

1. Preloaded modules conceal imports. Measure in fresh installed interpreters.
2. A copied or reordered registry can look equal. Require ordered identities and actual resolution.
3. Deferred imports can become eager or change guard failures. Check both the statement location and call behavior.
4. Local success can hide broken reopening. Exercise both recovery profiles and retained history.
5. A smaller import set can break a managed caller. Preserve the re-export and explicitly exercise managed and denied paths.

### Task 1 — Characterize, change and verify the three import sites as one slice

**Proposed file allowlist**, relative to packages/aitm-core. No other tracked product files.

| Action | Path and symbol |
|---|---|
| Modify | src/aitm_core/cli/lifecycle.py:37, module import only |
| Modify | src/aitm_core/recovery.py:240, _reopen_operation import only |
| Modify | src/aitm_core/reviews/activation.py:305, _local_basis import only |
| Create | tests/unit/test_workflow_registry_consumers.py, two isolated guard tests below |
| Create | tests_tooling/test_workflow_registry_imports.py, isolated interpreter checks below |

**Interfaces** — Consumers pass the existing WORKFLOW_BUILTINS tuple to load_extensions. No signature changes. Keep machine.slots, managed.integration_resource, HostedPhaseRequest and all existing fixtures unchanged.

- [ ] **1. Confirm authority and pins.** Record the owner's separate decision against exact document hashes and paths. Check dependency closure, clean source and planning revisions, native admission and any diff from the pins. Refresh caller searches for WORKFLOW_BUILTINS, patches, aliases and private integrations. Stop on material drift or supported rebinding. Require exact replay inputs and isolation before proceeding.
- [ ] **2. Capture baseline before editing.** Run the verification sequence below on unchanged trunk, starting with isolated unit tests. Record versions, wheel origins, test IDs, actual skips, guard failures, normalized outputs and private receipt hashes. Require both real test_c61 profiles, including original unverified close, reopening, scoped refusal, reconciliation and preserved old records. A mocked success or the packaged walk alone is insufficient.
- [ ] **3. Characterize both deferred callers first.** In test_reopen_registry_guard and test_local_basis_registry_guard use injected policy, profile, ports and spies. Parameterize enabled and withheld guard. Build the real registry with extensions disabled, assert the supplied tuple is machine.slots.WORKFLOW_BUILTINS, then filter only the selected guard in the negative control. Recovery must raise RecoveryHold with recovery-checkpoint-guard-unavailable before _id or reach an _id sentinel once when enabled. Activation must raise ReviewUnavailable with the existing missing-admission text before qualify_local_candidate or return the fake basis once when enabled outside review. Require zero writes. Run the new unit file with pytest on baseline. All four cases must pass.
- [ ] **4. Demonstrate the dependency failure.** In test_cold_lifecycle and test_deferred_registry_source use separate installed Python processes via sys.executable -IB -c with checked exit and captured diagnostics. For the cold test import lifecycle first. Assert the installed lifecycle AST has exactly one module-level WORKFLOW_BUILTINS import from aitm_core.machine.slots and lifecycle.WORKFLOW_BUILTINS is the defining tuple. Record ordered sys.modules snapshots for fresh baseline and candidate processes. Compare the surviving Core import sequence after accounting for removed dependencies. Investigate any unexpected order difference and stop for changed initialization or side effects. Assert claims and lifecycle_runtime remain and governed_state, incarnations, integration_resource, provision, retirement_fence and targets are absent under aitm_core.managed. For each lazy consumer inspect the installed function AST for the direct import as its first non-docstring statement and no module-level WORKFLOW_BUILTINS binding. The old wheel must fail for the extra imports and both old sources. Run test_registry_identity in its own fresh child with no consumer imported. Import only the slots and registry modules plus standard library helpers, use an empty enabled extension set, and build the registry before importing the forwarder. Assert 32 unique enabled IDs in baseline order, identical registration objects on resolution, and identical tuple and slot re-exports afterward. The compatibility case must already pass. Pin the ordered ID digest as SHA-256 of UTF-8 IDs joined by a single LF without trailing LF, expected 720ec0f66df37e921906f35a1281ad6967c3182391a04ee58b750fb02573afa3. Resolve all 32 slots before importing the forwarder and assert it remains absent from sys.modules until explicitly requested. Run the new files from the future test checkout with the original wheel first, then each candidate wheel. Run this tooling file against the installed baseline. Before step 5 retain sanitized red and green receipts under this story on planning with base revision, test file digests, test IDs, wheel hashes, assertions, actual failures and exit codes. Reject missing red cases and unrelated failures.
- [ ] **5. Make the minimum change after the red checks.** In each of the three listed sites replace only the following import, preserving indentation and lazy scope. Place only the replacement top-level import between machine.rework and machine.source_guards. Leaving it at line 37 would fail the configured Ruff I001 rule. Do not move any other import. Verify with uv run --offline --no-sync ruff check --no-cache --select I packages/aitm-core/src/aitm_core/cli/lifecycle.py. Leave the HostedPhaseRequest import intact. Change lifecycle first, recovery second and activation last. Rebuild the wheel in fresh state after each replacement. Recheck the affected test and expect only the remaining old-source cases to fail.

```diff
-from aitm_core.managed.integration_resource import WORKFLOW_BUILTINS
+from aitm_core.machine.slots import WORKFLOW_BUILTINS
```

- [ ] **6. Verify the candidate.** Require all new tests green, then repeat the full matrix. Confirm reduced cold imports and trace the staged lazy calls without a preloaded forwarder. Compare supported outcomes and all unexpected imports against baseline. Preserve the explicit managed route. Block on missing evidence, changed permissions, registration drift or no reduction.
- [ ] **7. Deliver only after authorization and gates.** Check git diff --check and the staged diff against the five paths. Commit the single slice as “Import workflow builtins from machine slots”. In a disposable checkout revert that commit, require the baseline tree and repeat the critical baseline checks. Against the restored wheel rerun the independently retained step 4 tests outside the reverted checkout. Require the same three red cases, passing identity digest, both test_c61 profiles, packaged walk, managed lifecycle, guard and provider refusals. Repeat the complete step 2 and 6 verification sequence on the reverted tree without adding the new files back. Include both recovery profiles, plain and traced packaged walks, provider lanes and private #1437 replay. Require the step 2 results and original dependency behavior. Confirm the restored tree passes its original suites without the new tests. Require independent code review, authenticated CI and trusted verification on the exact candidate. Revalidate after merge, refresh affected inventory and evidence and reconcile story housekeeping. If regression appears, stop and revert that single commit through the reviewed process. Restore prior wheels and rerun the failed checks and matrix. No force pushes or history rewrites.

### Verification sequence for step 2 and step 6

Run from the product root. Use the workspace interpreter for Core unit tests. Use a clean installed Core wheel and test dependencies for tooling and walks. Use matching Core and GitHub wheels for provider tests. Run new tests only once they exist. Follow the linked matrix for environment creation, version checks and full commands.

```bash
python -m pytest -q packages/aitm-core/tests/unit
python -m pytest -q packages/aitm-core/tests_tooling
python -m pytest -q 'packages/aitm-core/tests/integration/test_c61.py::test_evidence_only_rerun[local-rerun]' 'packages/aitm-core/tests/integration/test_c61.py::test_evidence_only_rerun[shared-stopped]'
python -m pytest -q 'packages/aitm-core/tests/integration/test_core_walk.py::test_complete_cli_walk[packaged]'
python -m pytest -q packages/aitm-github/tests
```

In steps 2 and 6 use clean unbound processes. Require extension().managed_lifecycle.factory to return None and both host factories to refuse with host-unbound. Check test_broker.py::test_recover_observed_fixtures and capture the fake provider return values. GitHub.publish and perform_managed must return unsupported, the latter with reason “M3 authority unavailable (#1176)”, with no send. These Python methods have no CLI exit code. Compare doctor CLI output and exit sequence 2, 5, 0 against [the recorded discovery checks](../../1441/plan/audit/README.md#verification-matrix).

Require local-rerun and shared-stopped both passing. Run the packaged walk plain and traced. Use test_cli_lifecycle_authority.py for both promote and demote, test_managed_lifecycle_cli.py for the managed routes and test_local_candidate.py for changed-candidate refusal. Compare promotion, demotion, review entry, signoff, restart identity, CLI text and exit status. Preserve managed lifecycle, pickup, refusal and explicit provisioning tests. Compare ordered registry IDs, versions, placements and status per interpreter, and object identity within each. Compare normalized records by relationships, retaining generated IDs and timestamps privately. Allow only intended dependency differences and expected build hashes. Verify wheel payloads against each installation, extension discovery, downstream imports, both provider CI lanes, doctor and fake send counts. Replay #1437 privately on both revisions including interrupted replies, terminal pairs and 14 current comparisons per story. Require zero unauthorized effects and no duplicate confirmed effect. Keep synthetic and live claims separate.
