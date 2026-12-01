# AITM test boundary after owner clarification

The study's 46-start probe was a disposable research experiment. Keep its Git responses as reference data. The production suite should assert AITM's behavior at its Git boundary. It should contain zero tests whose sole assertion is that standalone Git implements an operation such as ancestry, lease rejection or object storage.

## Why fixture setup is costly

In C32, installed_attempt publishes a workflow, seeds an origin, reads policy, installs a binding through the CLI and creates a candidate. The second worker then clones and fetches the fixture to recreate the same authority. In C595, expansion_fixture publishes a workflow, seeds an attempt and creates a draft before the first claim. close_origin reads the graph, then pulls and publishes a Stop event for each exercised origin. Most of this work in those tests establishes preconditions. Seed a tiny authority snapshot and its typed event history instead.

AdmissionService._view refreshes and checks committed AITM policy and pinned authority. That is production behavior. validate_history._walk checks that AITM's planning history starts at the configured root, stays linear and retains valid events. The checks revisit prior commits and trees each time a workflow scenario re-enters the validator. Exercise the validator against controlled commit, tree and event data. Exercise the admission service against controlled preflight outcomes and pins. Replaying both together through real Git on every workflow branch is unnecessary.

The former trace measured processes per completed test. It did not distinguish fixture-only calls made inside the test body from product logic and assertions, or record cat-file batch stdin. The count of 16 refers to normalized argv shapes across the archived cat-file family. It is a grouping of those same calls, with no execution reduction implied.

## What AITM owns

| Layer | What the test should assert | Test seam |
|---|---|---|
| Git command adapter | Exact argv tokens and types, cwd, environment, separators, binary stdin and order. Exact handling of stdout, stderr, exit status, missing objects and malformed/truncated responses. | Stub subprocess at the production adapter. Assert requests and feed controlled replies. |
| Planning validation | AITM accepts the right roots, parent chains, event histories and scopes, and rejects invalid or unavailable authority. | Stub the repository's commit, tree and blob data while running the actual validator. |
| C32 lease race | AITM binds the candidate, target ref and expected remote tip in its push. Given stale rejection and winner readback, it retains recovery evidence, grants no admission and launches no executor. | Assert the production Publisher command against a subprocess stub. Drive publication and admission against memory authority. |
| C595 custody | AITM prepares exact event bytes, requests the correct compare-and-swap and interprets verified readback. It retains the exact issue and claim on a closed attempt, creates no child, and preserves replay and fencing. | Assert the isolated index inputs, CAS argv and batch parser in unit tests. Drive the real reconciliation code with typed memory history and a fake issuer. |
| Test fixture | AITM's tests receive the necessary exact paths, refs, state and observations. | Seed directly. Tests of fixture logging and ordering can inject fake command observations. |

A fake subprocess reply for C32 uses a stale push result plus a subsequent observed winner. The production Publisher._push does not classify stale stderr as a business outcome. AITM derives its result from reobserved authority. The test must assert this distinction by passing the exit/output and subsequent observed state through the production path.

A cat-file case must verify AITM's emitted newline-delimited tree:path inputs and verify how its parser handles binary records, missing objects, trees and bad framing. The raw Git experiment already collected sample response bytes. Source validation remains in the unit suite with a fake Git response.

The archived smoke experiment stays in the spike evidence and is excluded from proposed suite tests. A live external call needs an explicit AITM-specific assertion and a demonstrated gap in controlled adapter coverage. Record that justification per call and count all real Git starts against the suite budget. No workflow branch should need real Git to manufacture its fixture. No automated test may create real GitHub issues or PRs.

## Migration milestone

Start with C32 and C595. Move every material AITM assertion into tests of the production adapter and workflow. Remove the redundant real-Git executions only after the replacement coverage passes. Then repeat by caller, starting with C38, C95, C22, C20/C21 and C35. Report exact effective test coverage, test IDs, fixture-phase attribution where observed, runtimes and real Git starts. Preserve both unit floors, strict integration ratios, exact CI qualification and branch gates. This clarification changes the implementation target. The earlier raw-Git probe and its peer review remain historical evidence.
