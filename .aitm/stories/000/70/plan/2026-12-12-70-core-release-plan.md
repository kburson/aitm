# #70 Core release preparation implementation plan

> Use the executing-plans workflow and validate each negative case before delivery.

Build the publication workflow, immutable candidate handoff, and user-facing first-release material at the #69 landing. [Design](../design/2026-12-12-70-core-release-design.md)

## Acceptance boundaries

Keep product version 0.1.0 and existing Python and dependency requirements. Follow #69's selected build, lock, and packaging test paths. Require approval of this exact plan before implementation and separate review with exact hosted validation before source merge. Live publication belongs to #72.

## Tasks

1. Candidate identity. Add `tools/ci/core_release.py` to validate a C59 artifact directory and serialize the canonical release manifest. Bind source and tree to the verified checkout, version to the project and wheel metadata, and the operation to the expected SHA. Test metadata mismatch, changed wheel or recipe, unsafe or duplicate manifest inputs, and two builds with the same identity.
2. Reconciliation. The release command observes GitHub through the bounded transport. Validate canonical tag, release state/body, target commit, exact asset roster and each returned checksum. Stabilize a matching draft with numeric release and asset authority, then publish and read back. Test absent/existing/refused state, wrong tag/source, mutated or unknown asset, another operation for the same version, incomplete draft, complete replay, and each uncertain mutation. Uncertainty never invokes the next write. The output is a verified manifest plus provider IDs, tag target, and observed URLs. Report lifecycle facts for #71/#72.
3. Workflow. Add `.github/workflows/core-release.yml` with a read-only PR candidate job and a trunk-only manual publishing job. Pin the checkout and artifact actions to reviewed repo versions. Pin the controller checkout and take an exact source archive before invoking C59 from its package tree. Test the controller/source split and reject missing or nonancestor manual commits. Build once and validate the wheel and dependency recipe. Transfer the verified artifact and manifest to the gated publish job without rebuilding. The write job independently checks the transferred manifest hash and each asset's underlying bytes before any mutation. Verify ancestry, manifest hash, explicit operation inputs, repo identity and ref, once-per-version concurrency, and least necessary permissions for each job. The run name safely correlates the exact version, source and expected SHA for dispatch reconciliation. Verify on the GitHub PR using disposable candidate inputs, and test that no push/tag event or fork PR can execute publication.
4. Documentation and delivery. Add `docs/learn/core-overview.md` as the distribution README and `docs/release/core-m1.md` as the exact candidate/operation handoff. Describe first CLI setup and checks, library choices, how to observe a lost dispatch, and how the separately authorized verifier consumes a published record. Run `uv run --locked --package aitm-core python -m pytest -q packages/aitm-core/tests/packaging/test_release_workflow.py packages/aitm-core/tests/packaging/test_wheel.py` and verify Ruff, actionlint and trusted exact hosted CI. Keep both packaging entries outside ordinary collection with explicit-use tests, preserving the accepted relative test inventory. Retain the candidate and source review, merge to the literal parent, and read back the story's completed status.

## Tests and interfaces

`identify(directory, version, source, tree, expected_sha256)` returns the manifest derived from verified bytes. `reconcile(manifest, destination, provider)` takes an observable release adapter and returns an observed release, surfacing refusal and uncertainty to the workflow. Candidate-only execution has no release credential. Keep direct provider commands bounded and register any newly detected external-call boundary in the existing ledger.
