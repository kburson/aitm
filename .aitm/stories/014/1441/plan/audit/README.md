# AITM cleanup audit · #1441

**Decision requested from Kendrick** — [Review the four options](candidates.md). One small import change looks worthwhile. A separate predicate extraction is optional. Keep the two authorization closures and unresolved adapters. No removal or quarantine is justified. This evidence makes no change to the product and grants no authority to start #1442.

Codex, 24 December 2026 UTC. Source [6fb3d9018b1bfb27c32b715683b2fd0d11de1340](https://github.com/kburson/aitm/commit/6fb3d9018b1bfb27c32b715683b2fd0d11de1340) incorporates #1443. Clean planning input 2ffb87a35311e8898ef87367b1874e1dd96ff4b2 after #1440 closed. The later #1440 housekeeping correction changed no source inputs. See the [execution record](../delivery-checklist.md) for final evidence revision, review and reversal. This is manual planning evidence. No live qualification, release, selector change or implementation follows.

## What was counted

- [Inventory](inventory.csv) covers every tracked path once. Core 704, GitHub 40, Usage 219, Viewer 55, TIA 14, History 13, Agent Cost 10, tools 243, .github 25, docs 25 and root 10. Total 1,358. All bytes hashed. No paths dropped. Ten archive or generated inputs have metadata only. Non-Python inputs have no Python AST. Purpose labels follow path conventions rather than semantic ownership.
- [Caller index](callers.csv) records 60,889 distinct references. Filter caller for outgoing and callee for incoming. There are 17,520 static import edges, 91 registry edges, 17 additional source mappings, 33,292 possible references and 9,969 external or unresolved references. Last group includes standard libraries, computed names, config and command text. No whole-program reachability claim. File-level alias matching can combine unrelated local bindings. Strings, paths and possible calls require confirmation. Lines over 1,400 characters skip the text matcher. The AST pass still covers every Python input.
- The registry includes 77 CLI routes and 14 managed handlers. Eight distribution entries and four GitHub factories are listed separately. See [hand traces and seven scenarios](overlap.md) and [authority](authority.md). Traces do not resolve reflective access, all generated artifacts, installation-specific launchers or downstream consumers. Private caller observations are described separately. Require named maintainer confirmation to clear these unknowns.
- [Dispositions](dispositions.csv) contains 1,358 primary * rows and eleven symbol exceptions. A primary keep (1,313) preserves current scope without asserting active use. Unresolved (45) flags product paths without indexed non-test inbound references except direct private evidence. The first two callers are examples. Counts are distinct other tracked paths, including possible references. Owner means component responsibility. Scope-only confidence does not certify the API. Unknown users, test-only references and absent documentation cannot establish retirement. See [Q1 on transport idempotence](authority.md#q1--who-owns-retry-idempotence-for-terminalapply) before relying on a retry guarantee. Every override requires a written contract-owner decision before action.
- [Exact comparisons](duplicates.csv) compare complete AST dumps including names for product Python functions spanning at least five physical lines. No comment or line-offset comparison. The two pairs are explained in overlap.md.

## Reproduce in disposable state

Use a clean checkout of the exact trunk revision and separate scratch copies of this directory. Use Bash, macOS 27.3 arm64, Git 2.42.1, uv 0.10.6, CPython 3.13.9, Node 26.8.1 and npm 12.0.2. The [version list](versions.txt) is the isolated test environment excluding AITM itself. Workspace and pinned lane use the same runtime dependencies with execnet 2.1.2, pytest-xdist 3.8.0 and ruff 0.15.22 in place of coverage. The standalone doctor resolver uses runtime dependencies only. Use offline caches, empty global Git configuration for fixtures, no operator credentials and no hosted transport.

1. Set audit to an absolute scratch copy. From trunk run bash "$audit/wheels.sh" and compare [wheel hashes and installed payload counts](wheels.txt). The final columns count non-directory files outside dist-info and callable registered entries. Each wheel payload was compared byte-for-byte with its installed files. Import each package root and load all its entry points. Build Viewer assets in an exported copy. For History isolate legacy GitHub at a7d9041914111f41318892b05c3bace4f34d88f1, matching the workflow wheel digest. Both environments here use audit Core. These are compatibility probes, not full downstream suites.
2. Install the matching Core and GitHub wheels in a fresh uv venv with uv pip install --offline -r "$audit/versions.txt" and both wheel filenames. For the walk install only Core with the same requirements in another fresh environment. Let py and walk denote the absolute respective interpreter paths. From trunk run the following. Keep PID files, attempts and raw logs private. Use empty scratch paths for each run. Confirm the pin before running tests.

```bash
export UV_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
"$py" -IB "$audit/inventory.py"
"$py" -IB "$audit/classify.py"
"$py" -IB "$audit/probes.py" | diff - "$audit/imports.txt"
"$py" -IB "$audit/boundaries.py" | diff - "$audit/authority-checks.txt"
"$py" -m pytest -p no:cacheprovider -q packages/aitm-core/tests_tooling
"$py" -m pytest -p no:cacheprovider -q packages/aitm-github/tests
bash "$audit/lanes.sh"
bash "$audit/doctor.sh"
mkdir "$audit/processes"
"$walk" -m pytest -q -p no:cacheprovider 'packages/aitm-core/tests/integration/test_core_walk.py::test_complete_cli_walk[packaged]' > "$audit/plain.log"
"$walk" "$audit/childtrace.py" > "$audit/traced.log"
"$py" -IB "$audit/observe.py" "$audit"
"$py" -IB "$audit/verify.py"
```

3. Compare outputs separately from raw logs. The digest manifest covers the published artifacts only. In the original evidence directory run shasum -a 256 -c SHA256SUMS. Differences after regeneration require inspection. Do not republish private traces. [Observations](observations.csv) count distinct child processes per module top-level entry or code name. A code name can denote a class body or comprehension and can collide within a module. Recording uses the main thread in direct aitm children, excluding pytest. It does not count every call or prove network effects. Blank means unobserved or inapplicable, never inferred zero.

## Verification matrix

| Surface | Procedure and result |
|---|---|
| Core | Workspace .venv/bin/python -m pytest -p no:cacheprovider -q packages/aitm-core/tests/unit passed 5,303. Includes test_c41 managed intent, test_recovery_custody retained images, test_c88_hosted_refresh closeout origin and test_metrics_reduce legacy fixture. |
| Tooling | Initial editable run failed the import-isolation check because src was visible. Installed run passed 54. Five native Linux checks skipped on macOS in test_binding_recovery_export:12, test_delivery_git_observations:38, test_setup_git_observations:15 and test_setup_state_filesystem:14,39. |
| Provider | Dedicated Bash process used an absolute extracted GitHub source directory on PYTHONPATH. diff -qr -x __pycache__ against the pinned package and resolved __file__ equality both succeeded. Verified no mounted runtime, two host-unbound refusals, adoption unloaded and unbound direct doctor. Workspace python -m pytest -q -p no:cacheprovider packages/aitm-github/tests/test_{project24,ordered,githost,host,backlog,projection}.py passed 245. Unset PYTHONPATH. Matching wheels passed all 566. Local workflow lanes with pinned ad86ece8 Core and candidate Core passed 236 and 330, including the legacy metrics refusal. These overlap. |
| Discovery | doctor.sh builds separately from pinned sources using uv pip install --offline without lock enforcement. Disposable trunk seed with no remote, test_c11 review policy, disabled extension. Doctor 2 before activation, init 4, commit three bootstrap files, init 0 with init_provider pending, doctor 5. Enabling only GitHub in a separate commit gave doctor 0, unbound host, qualification unknown, retained receipt reminder and #1176 hold. |
| CI | [Merged trunk CI](https://github.com/kburson/aitm/actions/runs/51626534590) and [provider](https://github.com/kburson/aitm/actions/runs/51626534541) succeeded. [Same-tree gate](https://github.com/kburson/aitm/actions/runs/51624025392/job/159567976703) reported 591 integration tests of 10,739, or 5.50%. No product tests added. |
| Installed walk | Both plain and instrumented tests passed with the Core wheel (854.39 and 901.43 seconds). The editable controls also passed (805.79 and 853.15 seconds). No timing comparison intended. The wheel probe reported all 34 intercepted CLI invocations, 222 module entries by distinct name and 2,357 distinct module/code name pairs. graduate_local and resume each entered in one process. Seven loaded managed.integration_resource. Tests assert delivered signoff and restarted operation identity. |

## Synthetic delivery and recovery

Use retained [#1437 inputs and procedure](https://github.com/kburson/aitm/blob/686f6d1d9d5efab2809eae4e933c24c9efe35a44/.aitm/stories/014/1437/plan/results.md) with [selected input hashes](fixture-inputs.txt). Private launchers are required. The published evidence alone cannot recreate the private fixture. Confirm the two package trees and root configuration files are identical to 8a6e0056c. Export from the audit pin to fresh isolated storage. Build both wheels offline. Check installed bytes, deny network in parent and child, use fresh synthetic keys, disposable repositories and file-only Git. Run setup, reproduce, finish, proceed and child-run in that order. Never reuse the prior stores. Keep raw signed records private.

The fresh issuance run recorded seven refusals, one new child, one claim, one owner and one graduation. Losing the response after persistence left projection pending. Recovery and replay caused zero additional issues or record changes on replay. The board exercise retained one membership, one status assignment and one receipt. Missing, inactive, hidden-board, drift, forged and foreign cases held. Verified and replay cases were eligible.

Managed pickup and review succeeded. The fixture interrupted integration and terminal publication after persistence and resumed each. Hidden confirmation held. Repeated action verification returned completed. child-check verified one child terminal receipt and exactly one close plus one Done. Run epic/child-check.py, parent.py, seal.py seal, the close harness in missing, stale and current modes, then ack twice, paudit.py, child-check.py and post.py through the offline launcher. No product code changed.

Two harness assertions incorporate the documented #1437 findings. Missing child proofs held without a diff. Stale proof held with only the operation and housekeeping intent added in the bare records repository. Both lacked terminal effects. The aggregate guard was verified from the durable guard event joined to signoff instead of assuming a leaf trace would fire. The current parent recorded aggregate-required-scope-current. The signed effect and acknowledgement matched the operation and the parent also had exactly one close and one Done. CLI publication verified separately from the stored operation's not-applicable publication. Read-only audit rejected drift. Both manifests had all 14 comparisons current with zero proposals. These are synthetic readbacks, not evidence of field repairs, production security or external adoption. No new parent PR. [Retained result digests](fixture-results.txt) identify this run only. Fresh keys and histories will produce different bytes.
