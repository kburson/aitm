# Spike #631 — External API test calls and bounded direct Git contracts

The reviewed probe passed on macOS with **35 direct Git calls and 11 Git children, 46 total**. It exercised **19 non-setup command families**, used two bare-repository initialization calls and made zero GitHub requests. The maximum for any family was four starts, including children. The direct commands took 1.282 seconds in aggregate, including subprocess startup.

## Baseline

The archived local audit at draft #628 head 960fd3bb7e94db31aa9b34031e31a678f96f00b7 used Git 2.42.1. It recorded 4,091 distinct pytest nodes, with one Usage watcher failure, and 267,003 Git starts with exits. The spike used /usr/bin/git, Apple Git 2.54.0. These runtimes do not form a same-version benchmark. The archive does not cover hosted Linux or every hosted job.

| Archived scope | Process starts | Command families | Mode buckets | Literal argv vectors | Normalized vectors |
|---|---:|---:|---:|---:|---:|
| Direct | 256,642 | 44 | 70 | 22,287 | 10,676 |
| Git children | 10,361 | 24 | 29 | 468 | 137 |

Direct and child scopes share some Git command names. Mode buckets preserve selected behavior flags, such as cat-file batch versus type. Normalization masks cwd, generated object IDs and temporary directories while retaining flags, other ref names, selector forms and order. Semantic case counts are a separate judgment. The old trace did not capture cat-file batch stdin. The new probe captures its exact, synthetic stdin.

| Direct family | Baseline calls | Literal argv | Normalized argv | Direct probe calls | Observed contract |
|---|---:|---:|---:|---:|---|
| rev-parse | 69,023 | 4,767 | 2,282 | 4 | SHA-1 format, commit-to-tree, missing object, exact local ref |
| cat-file | 48,100 | 1,080 | 16 | 2 | Type lookup and exact batch framing for custody bytes, a binary blob, a tree and a missing object |
| symbolic-ref | 37,970 | 2,782 | 2,186 | 2 | Symbolic target and direct-ref refusal |
| check-ref-format | 29,310 | 570 | 47 | 2 | One valid and one malformed ref |
| ls-tree | 25,198 | 905 | 22 | 2 | Recursive NUL records and literal metacharacter path |
| merge-base | 14,773 | 1,192 | 5 | 3 | Ancestor, sibling rejection and unrelated histories |
| update-ref | 3,370 | 2,962 | 2,182 | 2 | Exact CAS success and stale CAS failure |
| push | 441 | 363 | 24 | 2 | Winning and stale leases with exact remote and local refs |

The full endpoint and before/probe tables include file transport, pinned fetch, custody index/commit, setup, and Git-owned children. Git uses non-Git shell intermediaries for some local transfers. Those shell processes are outside the Git-process counts.

## Why the calls recur

C32 and C595 alone generated 50,346 direct calls and 1,745 Git children. Their direct calls use 3,168 literal argument vectors even with exact fixture paths and object IDs. That leaves 47,178 repeated argv occurrences. The C595 lost-ack test made 640 identical ref-format checks and 652 identical policy-ref lookups in one repository. Workflow tests call real policy preflight and state publication during setup and around each transition. Each repeated history validator walk reads earlier commits, trees and changed records. More fixture transitions enlarge the history the next step rechecks.

The probe seeded two disposable bare repositories with deterministic objects. Two independent candidates pinned the same remote tip. The winning push returned 0. The stale push returned 1 and reported stale info. The remote retained the exact winner and the local ref retained the losing candidate. A separate isolated index staged synthetic custody bytes, verified the expected commit OID, used an exact CAS, refused a stale CAS and read the exact record back. This proves installed Git behavior. Testing the production reconciliation decision with the same semantics remains implementation work.

The static inventory found **10 source-visible GraphQL operation shapes**, five queries and five mutations, and a separate REST update. Two repository.issues queries have distinct selections and cursors. Their historical per-operation live counts are Unknown. Source-visible Core ports such as IdentityProvider.dispatch, IdentityProvider.observe and GitHostProvider.observe_delivery get typed local doubles. No provider coverage is inferred outside this checkout. The proposed GraphQL fixture cases assert the request document, variable structure and response, with no live issue or PR creation.

## Refactor sequence

| Existing work | Retain a real boundary | Move into Python units |
|---|---|---|
| C32 test_admit_stop_orders, 21,083 direct | Shared winning/stale lease and exact refs | Actual admission and dispatch logic on memory authority. Assert preflight pins, stale candidate, replay, Pending/no receipt, cancellation, Stop precedence, reconnect and no second launch. Feed captured Git failure and observed winner into production readback. |
| C595 test_lost_reply_reconciles_exact_issue_on_closed_origin and test_stop_before_claim_cannot_send_or_publish_claim, 29,263 combined | Custody byte round trip and exact CAS | Keep production identity write and reconciliation on typed memory history. Inject Stop before claiming and before sending, one lost acknowledgement, wrong holder, no fence, ordered no-child and positive evidence. Assert 0 or 1 sends as appropriate, Pending/no issue, exact retained claim, verified issuance and immutable terminal replay. |
| C38 test_effective_review_is_published_with_clock_and_stop_precedence, 17,596 | Justify reviewer transport independently | Verify exact review pins and Stop/result ordering with fake publisher and reviewer. |
| C95 test_managed_selection_uses_exact_capture_without_successful_fallback_laundering, 15,835 | Isolate any installed capability probe | Drive stale, invalid and valid capture/fallback choices with deterministic receipts. |
| C22 test_graduate_links, C20 test_identity_once and C21 test_allocator_two_clones, 38,870 combined | Reuse the same ref/lease proof | Assert graph writes, idempotent issuance, competing local allocation, positive/negative issuer observations and exact links with the memory transaction backend. |
| C35 test_captured_run, 10,843 | Actual artifact or process capture where required | Preseed exact Git identities and verification inputs. Move unrelated policy setup to stubs. |

Use the existing subprocess seam to assert exact argv, stdin, environment, exit mapping and malformed/truncated responses. Keep workflow decisions under test with typed memory transactions. Replace fixture-only Git setup with seeded bytes where no assertion depends on Git. The endpoint CSV marks worktree porcelain, merge-tree conflict framing, index/working-tree path framing and other unresolved cases for explicit proof ownership. Preserve independent non-Git contracts.

## What remains to prove

The 46-call macOS experiment leaves 54 calls below 100 on one run. If a second platform has the same footprint, both would use 92 before any remaining tests. Linux and hosted counts are unmeasured, and the experiment is not a refactored test suite. The implementation should reserve one serial Git contract shard per platform, retain each full-suite test and proof owner, and reconcile the exact Git counts for all required hosted jobs. Preserve both hosted unit floors, strict integration share, coverage and branch gates. Re-evaluate repeated gate execution in the aggregate process budget.

## Reproduction

The independently accepted plan is plan.md. Run probe.py alongside it with Python and supply a nonexistent output directory. probe-preflight.json binds the predicted custody and competing-candidate OIDs. sample-summary.json holds the measured counts and Git version. The full call and Trace2 receipts are available in the local run-macos directory. The source/protocol table has suggested boundary cases for fixture testing. It does not claim production GraphQL fixtures were executed in this Git experiment.
