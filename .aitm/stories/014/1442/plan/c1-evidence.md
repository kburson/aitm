# #1442 · C1 execution evidence

## Before the three source edits · 24 December 2026 UTC

Base 6fb3d9018b1bfb27c32b715683b2fd0d11de1340, branch codex/1442-c1-registry. CPython 3.13.9, uv 0.10.6, isolated wheel environments using the [audit pins](../../1441/plan/audit/versions.txt). The baseline Core wheel SHA-256 was 7cb214cffb41282add32e0f3becfcd5f3380edae00ddacac5be315d0a6d684e6. GitHub 0.2.0 was a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa.

- Core unit 5,303 passed. Installed tooling 54 passed and five native Linux skips on macOS. Both test_c61 profiles local-rerun and shared-stopped passed, including scoped refusal, original close preservation and final recovery. Plain and traced packaged walks passed. 34 CLI processes recorded.
- Provider suite 566 passed. Overlapping pinned and candidate lanes 236 and 330 passed. Wheel payload and consumer checks passed. The disposable doctor harness initially substituted the wrong venv path. Corrected the scratch harness before rerunning. Doctor 2, 5, 0. Both unbound factories held, no runtime, publish unsupported and perform_managed unsupported with M3 authority unavailable (#1176). Zero unauthorized fake sends.
- Repeated the private #1437 procedure in fresh offline state. The child and parent recovered interrupted responses, retained signed terminal evidence with exactly one terminal pair each, and had 14 current comparisons each with no proposals. No live qualification.

## Red and characterization receipts · 18:47 UTC

Using the unchanged installed wheel and the proposed tests in the checkout. Run pytest -p no:cacheprovider -q on the two files below. No source edits yet.

| Test path relative to packages/aitm-core | SHA-256 |
|---|---|
| tests/unit/test_workflow_registry_consumers.py | 715605768cf03853970f7a3f0237b1662a85a0b1c41d9224191ddc1cccfd77ed |
| tests_tooling/test_workflow_registry_imports.py | 0deb7f7e7f99393f7c24cce19c556e67d6cd9903833aa98595db2f0ecaec5568 |

The isolated unit run exited 0. Both Boolean cases each for test_reopen_registry_guard and test_local_basis_registry_guard passed. Combined run exited 1 with five passes including test_registry_identity. Exactly three failed as required.

- test_cold_lifecycle found governed_state, incarnations, integration_resource, provision, retirement_fence and targets.
- test_deferred_registry_source[recovery] and test_deferred_registry_source[activation] both identified aitm_core.managed.integration_resource in place of aitm_core.machine.slots.
