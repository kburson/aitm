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

## Candidate · [#1444](https://github.com/kburson/aitm/pull/1444)

Head 6ebc607a99ddfea591a31dc3bf920323097c83f2 targets trunk 6fb3d9018b1bfb27c32b715683b2fd0d11de1340. Tree cd601aea70abb9489997231f65dac5e96b1a07b6. The tested index matched the committed tree and the remote head. Diff contains three changed import statements and two new test files. Ruff lint, format and git diff --check passed.

| Wheel after each edit | SHA-256 | Expected red cases remaining |
|---|---|---|
| Lifecycle | 1dd1a8648e62881c0d3656ec4fde1e1a9f5995db464199e3927fc905a8e3bf59 | Recovery and activation |
| Recovery | b7ba2999663640f56135f4a4c8998d6fb99b98d7163d94327f7a5dd5f041b397 | Activation |
| Activation | 628890138a7141997c784486cb342ad4129e1a49026aae8b99549d7f1306154d | None, eight passed |

Only the three source payloads and wheel RECORD changed. GitHub wheel identical. Both lane checks and all downstream installation/import checks passed. Unit 5,307 passed. Tooling 58 passed, five native Linux skips on macOS. Provider 566 passed, including managed refusals, plus overlapping compatibility lanes. Unbound diagnosis, exit codes, before/after publication and authority controls matched. Both fresh test_c61 profiles passed. Plain and traced packaged walks passed. All 34 traced CLI processes reported in both builds. Resource module loads fell from seven to zero. Five lifecycle and two activation calls remained. Explicit managed operations retain the old entry points.

Cold lifecycle now loads two managed submodules instead of eight. The six expected dependencies disappeared. The additional cold import reduction is aggregation, previously pulled through integration_resource and managed.targets for AggregatePlan. The sorted direct import advances machine.slots and its machine.actions dependency before kinds and transitions. Verified that exact order delta with no other changes. Explicit late imports preserve AggregatePlan and HostedPhaseRequest identity. Both builds resolve all 32 registrations to identical objects within each process with ordered IDs, versions, placements and status unchanged. The private synthetic parent reached the same aggregate guard after child recovery. No changed initialization effect observed.

Private offline replay produced one child, one membership, zero duplicates, seven issuance refusals, matched board decisions, interruption recovery and a signed close plus Done per story. Both returned 14 current comparisons with zero proposals. Only normalized facts are compared across synthetic identities. This is no evidence of live field repairs or production adoption.

## Reversal verified · 24 December 2026 UTC

Disposable revert 94bdcc08a4b28895fd5b976d3a5d4cde30f25e3a of 6ebc607a99ddfea591a31dc3bf920323097c83f2 exactly restored tree 9ec831d3a9dd1e523e9deea1965a8bc4723e037b. Retained the revert privately as a verified bundle. Restored Core and GitHub payloads matched baseline. 5,303 units passed. Both recovery profiles, plain and traced walks, provider and downstream checks passed. The original cold order returned, including seven resource imports across 34 CLI calls. The unchanged eight new tests against the restored wheel reproduced only the cold lifecycle and two deferred source failures. Five passed.

The network-isolated replay recovered the child and parent, verified the terminal pairs and found 14 current comparisons and no proposals for each. No duplicate creation. All three private replay manifests passed digest verification. SHA-256 values in baseline, candidate and reverted order follow.

- 5f0011ea19748f93f24747ea80c794387df789a9dae5ff5a49cd5041c3e7934a
- 80f53caffec415726934a5ddb03affc8b69f9e985f936d17d8de2a6ef49bb29f
- df9683aea92ebc1b822ee08a7f89ff77ebdccaa610ccf95ccb94013c90537b9c

## PR #1444 hosted checks · first head

The [trusted CI run](https://github.com/kburson/aitm/actions/runs/51653197361/attempts/1) passed verification on the candidate tree. The separate integration cap and coverage gate failed before calculating the share due to missing classifications. No merge. See [review and disposition](delivery-checklist.md).

| Check | Result |
|---|---|
| [python-base](https://github.com/kburson/aitm/actions/runs/51653197361/job/159664074638) | SUCCESS |
| [Core test plan](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664066770) | SUCCESS |
| [Core release candidate](https://github.com/kburson/aitm/actions/runs/51653195339/job/159664064853) | SUCCESS |
| [agent-cost](https://github.com/kburson/aitm/actions/runs/51653195417/job/159664063861) | SUCCESS |
| [github-provider](https://github.com/kburson/aitm/actions/runs/51653195300/job/159664064074) | SUCCESS |
| [tia](https://github.com/kburson/aitm/actions/runs/51653195292/job/159664064118) | SUCCESS |
| [history](https://github.com/kburson/aitm/actions/runs/51653195311/job/159664063833) | SUCCESS |
| [viewer](https://github.com/kburson/aitm/actions/runs/51653195573/job/159664064413) | SUCCESS |
| [Measure core coverage](https://github.com/kburson/aitm/actions/runs/51653195289/job/159664064730) | SUCCESS |
| [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/51653195275/job/159664064047) | SUCCESS |
| [Measure tooling coverage](https://github.com/kburson/aitm/actions/runs/51653195289/job/159664064738) | SUCCESS |
| [Measure usage coverage](https://github.com/kburson/aitm/actions/runs/51653195289/job/159664064473) | SUCCESS |
| [Publish verified Core release](https://github.com/kburson/aitm/actions/runs/51653195339/job/159664194527) | SKIPPED |
| [Core released wheel (${{ matrix.host }})](https://github.com/kburson/aitm/actions/runs/51653195275/job/159664066618) | SKIPPED |
| [python](https://github.com/kburson/aitm/actions/runs/51653197361/job/159664074237) | SUCCESS |
| [Core wheel / Core wheel artifact](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664067456) | SUCCESS |
| [Collect full test inventory (linux)](https://github.com/kburson/aitm/actions/runs/51653195289/job/159664064246) | SUCCESS |
| [Build and archive the HTML coverage report](https://github.com/kburson/aitm/actions/runs/51653195289/job/159665424381) | SKIPPED |
| [Core hosted published-wheel qualification](https://github.com/kburson/aitm/actions/runs/51653195275/job/159664068612) | SKIPPED |
| [quality](https://github.com/kburson/aitm/actions/runs/51653197361/job/159664074601) | SUCCESS |
| [Core wheel / Core installed wheel (linux)](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664168470) | SUCCESS |
| [Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/51653195289/job/159665421935) | FAILURE |
| [file-checks](https://github.com/kburson/aitm/actions/runs/51653197361/job/159664074519) | SUCCESS |
| [Core wheel / Core wheel qualification](https://github.com/kburson/aitm/actions/runs/51653195435/job/159665204450) | SUCCESS |
| [Refresh GitHub Pages](https://github.com/kburson/aitm/actions/runs/51653195289/job/159665426360) | SKIPPED |
| [collect-evidence](https://github.com/kburson/aitm/actions/runs/51653197361/job/159666024652) | SUCCESS |
| [Core tests (unit)](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664258729) | SUCCESS |
| [Core tests (git-1)](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664258726) | SUCCESS |
| [Core tests (git-2)](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664258712) | SUCCESS |
| [Core tests (git-3)](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664258655) | SUCCESS |
| [Core tests (git-4)](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664258628) | SUCCESS |
| [aitm-ci](https://github.com/kburson/aitm/actions/runs/51653197361/job/159666152947) | SUCCESS |
| [Core Linux containment](https://github.com/kburson/aitm/actions/runs/51653195435/job/159664258443) | SUCCESS |
| [Core Python](https://github.com/kburson/aitm/actions/runs/51653195435/job/159669321377) | SUCCESS |
