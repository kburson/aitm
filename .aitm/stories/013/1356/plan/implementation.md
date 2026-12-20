# Existing-story local checks for #1239 · Implementation plan

**Draft for owner review · [Core epic #1356](https://github.com/kburson/aitm/issues/1356) · No pickup approved**

**Goal** — Qualify private installed identity and baseline Core unit checks against [#1239](../../../012/1239/story.md) without replacing its story, graph or history. The helper can later check an approved candidate. That later use and all export acceptance work remain in #1239.

**Architecture** — Use a read-only GitHub adapter and existing Git object reads to resolve legacy records. A trusted local process runs a fixed check and stores advisory evidence outside both repositories. The consumer rereads current authorities before displaying a result. Existing delivery controls alone decide readiness.

**Stack** — Python 3.13+, locked uv workspace, Core CLI and GitHub extension, SQLite, existing Git and private build tooling. No new service, database server, hosted workflow or release channel.

**Basis** — [Core master plan](../../../000/1/plan/master-plan.md), [installation design](../../../000/1/design/2026-12-19-1-installation-design.md), [#1239 pickup](../../../002/264/plan/viewer-pickup.md) and the local experiments below. This is a proposed local increment under #1. Keep the installation roadmap intact and defer general adoption, cross-customer trust and distribution. The old #1243 and #1249 sequencing is historical. Both are closed. No activation or grants carry forward.

## Decisions for review

1. **Scope.** Implement only the checks needed for this repository. Leave the epic unranked until reviewed. Sequencing it before #1239 is a recommendation, without adding a hard dependency to #1239.
2. **Trust.** Accept a single trusted operator and machine for advisory results. Do not build a signing service. A receipt from that machine cannot satisfy a review, trusted verifier, approval, merge, release or close gate. The proposed trust decision includes an explicitly selected GitHub CLI login that can write. Only the reader's operations are restricted. If a server-enforced read-only credential is required, hold for separate provisioning and requalification. Do not expand access in this epic.
3. **Existing discrepancies.** Hold by default. For the rehearsal only, propose explicitly allowing the exact pre-graduation draft event on #1 and the documented 140.6 versus 330 rank difference. Display both. Require separate acknowledgement of the observed fingerprints before running. No automatic rewrite or silent normalization. Changes invalidate acknowledgement.
4. **Exit.** Stop after private qualification and a handoff. Delivery of the export remains #1239. Approval of this plan alone does not authorize a production cutover. A green unit run alone cannot satisfy #1356. Require the entire #1362 evidence checklist.

## Operator experience

Proposed commands below are illustrative until implemented. Run the verified private executable by absolute path from a clean, isolated checkout. Select project, known account ID, approved CLI path and digest, private journal root and acknowledgement file in an operator-controlled profile outside the checkout. Keep credentials out of the profile, stories, arguments and logs. Refuse a missing or ambiguous selection.

| Proposed invocation | Observable outcome |
| --- | --- |
| `aitm --json local inspect 1239` | Show build, code and planning revisions, #1 parent, #1240 dependent, acceptance fingerprint, differences and holds. No writes. |
| `aitm --json local check 1239 --check identity --cycle <uuid>` | Use reviewed inputs and the built-in read-only identity check. Save a private attempt and outcome. |
| `aitm --json local check 1239 --check core-unit --cycle <uuid>` | On an explicitly selected clean candidate, run only the reviewed Core unit command. Bind the committed candidate and base separately. |
| `aitm --json local verify 1239 --cycle <uuid> --check core-unit` | Recheck current sources and receipt. Report advisory current, stale, failed or unavailable with a reason and next action. Repeated reads are safe. |

Use the existing CommandResult envelope. Only current successful evidence yields a successful verify exit. Surface failed checks even if the evidence was stored. Never report native Done or release-ready. No arbitrary command, backfill, recovery bind, duplicate draft, promotion, close or synchronization route.

## Global constraints

- The original GitHub repository and issue identify the work. Planning v0 retains the graph and events. Project 24 supplies current board fields. Require agreement on relevant shared facts. Preserve unknowns. A missing input cannot be inferred from a successful old run.
- Leave the trunk and planning refs, existing stories, board, policy, anchors, outboxes and pilot archives untouched by these commands. No init, migration, provider issuance, emergency bypass, force update or writes to GitHub. Routine planning and disposition stay in the existing process.
- Local evidence must remain private. Persist only IDs, hashes, allowed facts, safe diagnostics and timings. No tokens, raw bodies, source dumps or unsanitized process output. Do not turn synthetic effort into Actual. Retain separate cached input, new input, output and cost columns with unknowns and Linked PR at story closure.
- At pickup refresh all heads and wheel identities. The spike build f4c112179 is historical evidence only. The new parent link itself changes #1. Regenerate pins from reviewed current inputs. Never approve drift by refreshing silently.
- Budget 23 preliminary implementation agent-hours, excluding external waits, #1239 and follow-ons. Re-estimate at pickup and split before exceeding four hours per leaf. Keep all six in Backlog until reviewed. Use the executing-plans skill for sequential execution after approval. Sequential dependencies remain #1357 → #1358 → #1359 → #1360 → #1361 → #1362. No work on #1358–#1362 is authorized until the installed #1357 gate passes and pickup is approved.

## Review focus

| Condition | Required behavior | Coverage |
| --- | --- | --- |
| Same version, older PATH build or absent authenticated session | Refuse before capture | #1357 |
| Unnumbered historical draft and a different acceptance paragraph alongside a rank edit | Permit only approved exact exceptions, reject the rest | #1358 |
| Two writers, killed child or missing ledger | One attempt or explicit uncertainty, never a silent rerun | #1359 |
| Different command prints expected bytes | Reject before trusting output | #1360 |
| Branch moves or issue closes after successful execution | Recheck at use and block stale evidence | #1361, #1362 |

## Implementation sequence

Use the following task cycle on **each** story. Refine and approve the exact plan and JIT scope first. Start from an isolated `codex/` worktree. Proposed Core paths below are relative to `packages/aitm-core/src/aitm_core/`, GH paths to `packages/aitm-github/src/aitm_github/`. Test paths start at the repository root.

- [ ] Write the named failing test first. Run `uv run --locked --all-packages python -m pytest <test-file> -q` and confirm the specific missing behavior.
- [ ] Implement only the story contract. Repeat the focused command, run the configured Core unit command and affected package checks, lint and types. Use injected readers, clocks, process doubles and in-memory stores. Keep integration to external API exposure and at most 8% of automation. Run installed rehearsals separately.
- [ ] Commit the reviewed slice with its tests and operator notes. Open a draft PR. Require independent SAR/XPR, authenticated CI, trusted verification, disposition and exact integration evidence under existing policy. Verify merged source before credit. Never let the local helper approve itself.

### 1 · [#1357](https://github.com/kburson/aitm/issues/1357) · Private build and read-only inputs · 4h

- [ ] Add `packages/aitm-core/tests/unit/test_local_inputs.py` and `packages/aitm-github/tests/test_local_inputs.py`. Fake wrong origin, stale executable, unavailable object, missing page, partial GraphQL response, duplicate board item, expired session and attempted write. Assert no fallback to PATH, cached state or a default credential. Cover missing credentials, account changes, malformed JSON, missing or duplicate items, changed field types, continuation links, 401/403/429, late replies and deadline expiry. Use doubles for failures and every attempted write.
- [ ] In Core `local_checks/inputs.py` define `observe(selection, reader) -> Observation`. Verify installed executable and package digests against the reviewed private manifest, policy UUID, remote repository ID, exact trunk and planning heads, selected candidate commit/tree and clean working state. Reuse immutable read patterns from `cli/read_repository.py`. Require candidate ancestry from the declared base.
- [ ] In GH `local_inputs.py` implement a dedicated `LocalGitHubReader(selection, transport, clock).read() -> HostedFacts`. Core owns the read protocol. In the verified private environment an explicit composition function supplies the adapter to `observe`. Use the existing extension boundary and reviewed installed package identity. Never call `adoption.current()`, housekeeping `runtime()`, a disposable host or a write factory. No store initialization, bootstrap, new anchor, provider activation or new grants.
- [ ] Reproduce [#1363](../../1363/retro/findings.md) with the selected absolute `gh` executable and a fixed argument vector. Only `gh api --hostname github.com --method GET --include -H 'Cache-Control: no-cache' <fixed-path>` is allowed. Map named operations and validated coordinates to the paths below. No shell, arbitrary URLs, user-supplied query fragments, bodies, method overrides, GraphQL, POST or other verbs. Deny before process creation. The 15 calls below describe an application boundary, without a claim about wire traffic, redirects or intermediary caches.

| Allowed REST operations per complete observation | Calls |
| --- | ---: |
| Authenticated user at entry and exit, repository identity | 3 |
| User-owned Project 24 metadata, field definitions, filtered items for the repository and issue | 3 |
| Target, parent and dependent issues, plus parent sub-issues | 4 |
| Target outgoing and incoming dependencies, dependent incoming dependencies | 3 |
| Git ref heads for trunk and planning | 2 |

- [ ] Spawn from a neutral directory with stdin closed, the approved login HOME, fixed system PATH and noninteractive CLI flags only. No inherited tokens, debug flags, login prompt, automatic credential fallback or token extraction. Verify both user IDs against the selected account. Allow one observation per reader with a monotonic 60-second deadline and at most 15 seconds per call within it. Check expiry before dispatch and after return. Close on success or error. This expires the reader only. It cannot revoke the login.
- [ ] Require 200 and complete typed JSON. Reject pagination and inconsistent totals in this bounded graph. For Project 24 use the five approved numeric field IDs in the items request, validated against the schema for Status, Priority, Size, Rank and Estimate. The default returned Title only and names returned HTTP 400 in #1363. Require one active issue item with the expected immutable IDs. Verify repository and issue IDs in both directions. Discard unrelated payloads. Map missing or malformed responses to sanitized unavailable, mismatched facts to conflict. No raw body, token, traceback or cached success.
- [ ] **Installed gate before #1358–#1362.** From outside the checkout use the verified private interpreter in isolated mode and a qualification harness importing the installed adapter and Core observation function. This does not wait for #1361 CLI wiring. Run two fresh processes. Compare all named facts against live #1239, #1, #1240, Project 24 and pinned Git objects. Record both 15-GET traces, build provenance, unchanged refs, absent new anchors and no new credentials written by the reader. Require the empty-login refusal and zero transport dispatches for write attempts. If inputs move, hold and repeat with reviewed pins. Never mutate a live issue to test refusal.
- [ ] **Four-hour boundary.** At refinement or the first sign of overrun, split #1357 into build provenance and a new dependent reader-qualification story before exceeding the cap. Re-estimate and update both graphs and the rollup before resuming. Move #1358 behind both. Until then #1357 owns both proofs and its partial success cannot unblock any successor.

### 2 · [#1358](https://github.com/kburson/aitm/issues/1358) · Identity and graph · 4h after #1357

- [ ] In `packages/aitm-core/tests/unit/test_local_resolve.py` cover a valid minimal graph, same number in another repo, duplicate paths, missing endpoints, wrong direction, stale scope and changed historical line. Show every conflict without modifying the fixture.
- [ ] Add Core `local_checks/resolve.py` with `resolve(observation, acknowledgements) -> Snapshot`. Match immutable repository and issue IDs, number, URL, title, state and acceptance. Compare planning and hosted links in both directions. #1239 is a child of #1 and blocks #1240. A missing reverse hint is a discrepancy, never grounds to erase a declared edge.
- [ ] Pin raw hashes of story.md and events.jsonl for all three, relevant board values, scope, policy, code/base and planning revision. Retain exact issue and planning hashes even when a difference is acknowledged. Keep observations of unrelated history outside the identity key. Use explicit local acknowledgements tied to reviewed record digests and reason, never story-number conditionals. Define identity independently of the observation time. Include immutable IDs, URL, title, state, raw body and acceptance digests, parent and dependency IDs, the five board fields and the selected build. Exclude comments and GitHub updated_at from matching. Test a comment-only timestamp change as current and a one-byte acceptance edit as stale. #1355 pinned update time conservatively. This revision deliberately narrows that check.

### 3 · [#1359](https://github.com/kburson/aitm/issues/1359) · Private journal · 3h after #1358

- [ ] In `packages/aitm-core/tests/unit/test_local_journal.py` test identical and conflicting replay, competing reservations, interruption before and after execution, wrong project, missing database and incompatible schema. Inject a mandatory temporary root and separate test enrollment for every unit and integration case. Disable normal path discovery under test. Assert the real store cannot be opened even when the injected path is absent.
- [ ] Add Core `local_checks/journal.py` with `reserve(snapshot, cycle, check, spec_digest) -> Attempt` and `finish(attempt, receipt) -> Disposition`. Use private per-user application data outside Git. Require explicit first creation, restrictive permissions and a versioned store ID pinned separately from the journal. Reject ambiguous paths and symlinks.
- [ ] In SQLite claim repository ID, issue ID, project UUID, cycle and check transactionally before launch. Bind a fresh challenge and snapshot to the claim. Append exactly one result. Define these outcomes across #1359–#1361.

| Input | Result |
| --- | --- |
| First claim | Run once under its own challenge. Retain success or failure. |
| Identical completed check in the same cycle | Return replay and original outcome after freshness checks. No execution, second receipt or new credit. A failed result remains failed. |
| Pending or interrupted claim | Hold as uncertain. Never auto-relaunch. Investigate before deliberately opening another cycle. |
| Changed spec under the same key or receipt copied between cycles | Reject as conflict. A deliberate new cycle needs a fresh challenge and execution. |
| Verify, including after restart | Read only. Recheck freshness and integrity. Never claim, launch, append or grant credit. |
| Missing previously enrolled ledger | Hold. Never recreate automatically. Losing both store and enrollment defeats local replay protection. |

### 4 · [#1360](https://github.com/kburson/aitm/issues/1360) · Local checks and receipts · 4h after #1359

- [ ] Add `packages/aitm-core/tests/unit/test_local_runner.py`. Inject a process double for a no-op, exact-output mimic, failure, timeout, changed executable, dirty tree, child secret access, missing expectations, altered results, restart and mismatched challenge. Require wrong-command rejection even on exit zero.
- [ ] Add Core `local_checks/runner.py` with `run_check(snapshot, cycle, check, journal, process) -> Disposition`. Pin an operator-reviewed executable, argv, working directory, environment allowlist, policy and input digests, candidate commit/tree and expected result before launch. No shell, caller commands or host credentials. Check inputs again after exit. On test failure retain failure and refuse success. Use the journal dispositions above. Give the test process an isolated disposable HOME, explicit offline dependency paths, no CLI login, tokens, credential helpers or reader session. Test that no reader environment or secrets are passed. This separation assumes trusted reviewed code and does not sandbox a hostile process running as the same user.
- [ ] Limit operations to the installed identity comparison and the literal unit selection in `aitm.user.toml` at review time, currently `uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit`. Use a clean, disposable candidate checkout with isolated environment and offline dependencies. Never execute unreviewed project configuration. Require the approved selection, zero exit and actual collected passing tests for the unit result. Hold if result evidence is missing.
- [ ] Bind the observed invocation, challenge, return status, output digests and timing to the separate expectation. Use a local digest for consistency under the accepted operator trust model. Do not claim independent signature assurance. The #1354 dishonest-signer and lost-ledger counterexamples remain limitations. If independent attestation is required, stop and revisit scope.

### 5 · [#1361](https://github.com/kburson/aitm/issues/1361) · Fresh verification and CLI · 4h after #1360

- [ ] Add `packages/aitm-core/tests/unit/test_local_verify.py` and `packages/aitm-core/tests/unit/test_local_cli.py`. Script two reads for closure, board drift, dependency loss, stale base, rewritten planning, timeout, partial data, unrelated motion then stability, and replay after closure. Exercise missing session on all routes and confirm existing routes remain unchanged. Assert a comment-only timestamp change passes, an incidental parent-file change holds, and verification leaves the journal byte-identical.
- [ ] Add Core `local_checks/verify.py` with `assess(selection, receipt, reader) -> Assessment`. Obtain two independent observations directly at use. No caller-supplied cached snapshots. Both must match each other and all pinned relevant facts. Require stable planning head descended from the base. Accept an unrelated descendant only if all six file hashes still match. A new candidate or changed relevant record needs a fresh check. Preserve prior evidence. The parent pin covers the entire #1 story and event files. Even unrelated edits inside either file hold until reviewed and repinned. For each pair create two single-use readers and compare the #1358 fields. A replay of caller-provided snapshots is never a fresh read.
- [ ] Wire Core `cli/local_checks.py` through `cli/catalog.py`. In `cli/app.py` add an explicit local-only injection branch for the reviewed reader factory, distinct from managed lifecycle services. Compose the same installed adapter as #1357 for a fresh CLI process. Require inspection and two fresh observations before a launch, another pair after it, and a new pair for every verify or replay. A post-run hold keeps the receipt without a current verdict. Keep failure, stale and unavailable distinct. Never reuse a verdict to authorize a later action. A change restored between reads or made after the final observation can escape detection.

### 6 · [#1362](https://github.com/kburson/aitm/issues/1362) · Private qualification and handoff · 4h after #1361

- [ ] Write `packages/aitm-core/tests/integration/test_local_checks_cli.py` for the installed CLI boundary with disposable Git and fake hosted reads. Verify inspect, refusal, successful check, conflicting retry and replay from a fresh process. Keep the remaining cases in unit tests.
- [ ] Follow `docs/learn/private-build.md` for reviewed private artifacts. Record build provenance, wheel digests and executable selection. Add `docs/learn/local-existing-story.md` with session setup, explicit acknowledgement, commands, refusal recovery and exit. Have a fresh session use only that guide. Failure to establish the correct build or authorities stops qualification.
- [ ] With approved read access compare #1, #1239 and #1240 before and after. Verify issue identity and state, hosted relationships, relevant board fields, original planning file hashes, old history reachability, refs and clean checkout. Run the identity check and baseline Core units on the approved clean source. Restart and verify again. These are baseline checks, never candidate credit. On copies repeat receipt substitution and closure between attempts. Require a hold and no second execution. Use temporary stores and test selections for rehearsals on copies. Require exactly one attempt per check, a new current assessment on verify and no second launch on replay.
- [ ] Archive private results and sanitized links. On failure disable the local session, keep the journal and uncertainty records, and return to the existing procedure. There must be no remote effects to undo. If that invariant fails, stop and investigate before any further run. The qualification note must link each of the build, installed access, acknowledged identity and graph, baseline units, restart, refusal, unchanged-authority and teardown results. Any missing gate holds #1356. Record that export behavior, D2 and Viewer handoff are untested here and #1239 remains open.

## Handoff to #1239

| Gate | Evidence still required under the existing story |
| --- | --- |
| Refine | Agree a private, versioned export contract with Core and Viewer owners. Preserve consumers, visibility, source and lifecycle provenance. Review the [accepted design](../../../002/264/design/dependency-maps.md) and [implementation plan](../../../002/264/plan/dependency-maps-implementation-plan.md). |
| Implement after authorization | Keep the original issue, branch policy, backlog and history. Add isolated tests for the two-story missing reverse hint, direct blockers, containment, incomplete versus verified empty, missing fields, hidden intermediates, stale source and profile mismatch. Run local checks against the exact candidate in a new cycle. |
| Qualify and deliver | Qualify the private installed artifact and schema against shared D2 cases. Record compatibility, version, digest and Viewer handoff. Require independent review, authenticated CI, trusted verification, authorized integration and manual disposition. Retain Actual coverage, costs and Linked PR. |

No #1240 implementation, #1241 hosting, public release, new adoption wave, history conversion or automatic close. A local result cannot unblock #1240 by itself.

## Evidence behind the scope

[Build selection](../../1347/retro/findings.md) · [Graph continuity](../../1348/retro/findings.md) · [Operator lifecycle](../../1349/retro/findings.md) · [Fresh session](../../1350/retro/findings.md) · [Repository rehearsal](../../1351/retro/findings.md) · [Authority](../../1352/retro/findings.md) · [External attachment](../../1353/retro/findings.md) · [Receipts](../../1354/retro/findings.md) · [Freshness](../../1355/retro/findings.md) · [GET-only access](../../1363/retro/findings.md)

The prior plan review held the reader contract and epic exit criteria. This revision proposes explicit gates for both. #1363 demonstrated external GET-only feasibility under a trusted local login. Installed integration remains to be proved. No review or planning update grants implementation authority.
