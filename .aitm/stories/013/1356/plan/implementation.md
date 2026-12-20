# Existing-story local checks for #1239 · Implementation plan

**Draft for owner review · [Core epic #1356](https://github.com/kburson/aitm/issues/1356) · No pickup approved**

**Goal** — Let a fresh session use the installed Core CLI to identify [#1239](../../../012/1239/story.md), run a bounded check against its actual candidate and report whether the evidence still applies. Keep one story, its original relationships and its entire history.

**Architecture** — Use a read-only GitHub adapter and existing Git object reads to resolve legacy records. A trusted local process runs a fixed check and stores advisory evidence outside both repositories. The consumer rereads current authorities before displaying a result. Existing delivery controls alone decide readiness.

**Stack** — Python 3.13+, locked uv workspace, Core CLI and GitHub extension, SQLite, existing Git and private build tooling. No new service, database server, hosted workflow or release channel.

**Basis** — [Core master plan](../../../000/1/plan/master-plan.md), [installation design](../../../000/1/design/2026-12-19-1-installation-design.md), [#1239 pickup](../../../002/264/plan/viewer-pickup.md) and the local experiments below. This is a proposed local increment under #1. Keep the installation roadmap intact and defer general adoption, cross-customer trust and distribution. The old #1243 and #1249 sequencing is historical. Both are closed. No activation or grants carry forward.

## Decisions for review

1. **Scope.** Implement only the checks needed for this repository. Leave the epic unranked until reviewed. Sequencing it before #1239 is a recommendation, without adding a hard dependency to #1239.
2. **Trust.** Accept a single trusted operator and machine for advisory results. Do not build a signing service. A receipt from that machine cannot satisfy a review, trusted verifier, approval, merge, release or close gate.
3. **Existing discrepancies.** Hold by default. For the rehearsal only, propose explicitly allowing the exact pre-graduation draft event on #1 and the documented 140.6 versus 330 rank difference. Display both. Require separate acknowledgement of the observed fingerprints before running. No automatic rewrite or silent normalization. Changes invalidate acknowledgement.
4. **Exit.** Stop after private qualification and a handoff. Delivery of the export remains #1239. Approval of this plan alone does not authorize a production cutover.

## Operator experience

Proposed commands below are illustrative until implemented. Invoke the verified private executable by absolute path from a clean, isolated checkout. Select the read-only session and enrolled project outside the checkout. Never source credentials from a story or a command line.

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
- Budget 23 preliminary implementation agent-hours, excluding external waits, #1239 and follow-ons. Re-estimate at pickup and split before exceeding four hours per leaf. Keep all six in Backlog until reviewed. Use the executing-plans skill for sequential execution after approval.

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

- [ ] Add `packages/aitm-core/tests/unit/test_local_inputs.py` and `packages/aitm-github/tests/test_local_inputs.py`. Fake wrong origin, stale executable, unavailable object, missing page, partial GraphQL response, duplicate board item, expired session and attempted write. Assert no fallback to PATH, cached state or a default credential.
- [ ] In Core `local_checks/inputs.py` define `observe(selection, reader) -> Observation`. Verify installed executable and package digests against the reviewed private manifest, policy UUID, remote repository ID, exact trunk and planning heads, selected candidate commit/tree and clean working state. Reuse immutable read patterns from `cli/read_repository.py`. Require candidate ancestry from the declared base.
- [ ] In GH `local_inputs.py` provide the bounded reader for repository, issue, parent, dependency directions and Project 24 fields through an explicitly selected authenticated read session. Inspect `adoption.py` and `project24.py` for existing seams. Prove how a fresh process receives that session without native installation authority. If impossible, stop here and refine the adapter. Never broaden the disposable provider scope or invoke write factories.

### 2 · [#1358](https://github.com/kburson/aitm/issues/1358) · Identity and graph · 4h after #1357

- [ ] In `packages/aitm-core/tests/unit/test_local_resolve.py` cover a valid minimal graph, same number in another repo, duplicate paths, missing endpoints, wrong direction, stale scope and changed historical line. Show every conflict without modifying the fixture.
- [ ] Add Core `local_checks/resolve.py` with `resolve(observation, acknowledgements) -> Snapshot`. Match immutable repository and issue IDs, number, URL, title, state and acceptance. Compare planning and hosted links in both directions. #1239 is a child of #1 and blocks #1240. A missing reverse hint is a discrepancy, never grounds to erase a declared edge.
- [ ] Pin raw hashes of story.md and events.jsonl for all three, relevant board values, scope, policy, code/base and planning revision. Retain exact issue and planning hashes even when a difference is acknowledged. Keep observations of unrelated history outside the identity key. Use explicit local acknowledgements tied to reviewed record digests and reason, never story-number conditionals.

### 3 · [#1359](https://github.com/kburson/aitm/issues/1359) · Private journal · 3h after #1358

- [ ] In `packages/aitm-core/tests/unit/test_local_journal.py` test identical and conflicting replay, competing reservations, interruption before and after execution, wrong project, missing database and incompatible schema.
- [ ] Add Core `local_checks/journal.py` with `reserve(snapshot, cycle, check, spec_digest) -> Attempt` and `finish(attempt, receipt) -> Disposition`. Use private per-user application data outside Git. Require explicit first creation, restrictive permissions and a versioned store ID pinned separately from the journal. Reject ambiguous paths and symlinks.
- [ ] In SQLite claim a unique repository ID, issue ID, project UUID, cycle and check transactionally before launch. Append the result once under its challenge. Return an existing identical outcome without rerunning. Refuse a changed spec under the same key. An incomplete launch is uncertain. Preserve it, investigate and require an explicit new cycle. Never recreate missing history automatically. Losing both store and enrollment defeats local replay protection.

### 4 · [#1360](https://github.com/kburson/aitm/issues/1360) · Local checks and receipts · 4h after #1359

- [ ] Add `packages/aitm-core/tests/unit/test_local_runner.py`. Inject a process double for a no-op, exact-output mimic, failure, timeout, changed executable, dirty tree, child secret access, missing expectations, altered results, restart and mismatched challenge. Require wrong-command rejection even on exit zero.
- [ ] Add Core `local_checks/runner.py` with `run_check(snapshot, cycle, check, journal, process) -> Disposition`. Pin an operator-reviewed executable, argv, working directory, environment allowlist, policy and input digests, candidate commit/tree and expected result before launch. No shell, caller commands or host credentials. Check inputs again after exit. On test failure retain failure and refuse success.
- [ ] Limit operations to the installed identity comparison and the literal unit selection in `aitm.user.toml` at review time, currently `uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit`. Use a clean, disposable candidate checkout with isolated environment and offline dependencies. Never execute unreviewed project configuration. Require the approved selection, zero exit and actual collected passing tests for the unit result. Hold if result evidence is missing.
- [ ] Bind the observed invocation, challenge, return status, output digests and timing to the separate expectation. Use a local digest for consistency under the accepted operator trust model. Do not claim independent signature assurance. The #1354 dishonest-signer and lost-ledger counterexamples remain limitations. If independent attestation is required, stop and revisit scope.

### 5 · [#1361](https://github.com/kburson/aitm/issues/1361) · Fresh verification and CLI · 4h after #1360

- [ ] Add `packages/aitm-core/tests/unit/test_local_verify.py` and `packages/aitm-core/tests/unit/test_local_cli.py`. Script two reads for closure, board drift, dependency loss, stale base, rewritten planning, timeout, partial data, unrelated motion then stability, and replay after closure. Exercise missing session on all routes and confirm existing routes remain unchanged.
- [ ] Add Core `local_checks/verify.py` with `assess(selection, receipt, reader) -> Assessment`. Obtain two independent observations directly at use. No caller-supplied cached snapshots. Both must match each other and all pinned relevant facts. Require stable planning head descended from the base. Accept an unrelated descendant only if all six file hashes still match. A new candidate or changed relevant record needs a fresh check. Preserve prior evidence.
- [ ] Wire Core `cli/local_checks.py` through `cli/catalog.py` using existing dispatch and explicit read-only ports. Require inspection and fresh validation before running, then reassess after the run and on every verify, including replay. Keep failure, stale and unavailable distinct. Return no native delivery authority. A relevant change after the last read or one that changes back between reads can escape observation. Never reuse a verdict to authorize a later action.

### 6 · [#1362](https://github.com/kburson/aitm/issues/1362) · Private qualification and handoff · 4h after #1361

- [ ] Write `packages/aitm-core/tests/integration/test_local_checks_cli.py` for the installed CLI boundary with disposable Git and fake hosted reads. Verify inspect, refusal, successful check, conflicting retry and replay from a fresh process. Keep the remaining cases in unit tests.
- [ ] Follow `docs/learn/private-build.md` for reviewed private artifacts. Record build provenance, wheel digests and executable selection. Add `docs/learn/local-existing-story.md` with session setup, explicit acknowledgement, commands, refusal recovery and exit. Have a fresh session use only that guide. Failure to establish the correct build or authorities stops qualification.
- [ ] With approved read access compare #1, #1239 and #1240 before and after. Verify issue identity and state, hosted relationships, relevant board fields, original planning file hashes, old history reachability, refs and clean checkout. Run the identity check and baseline Core units on the approved clean source. Restart and verify again. These are baseline checks, never candidate credit. On copies repeat receipt substitution and closure between attempts. Require a hold and no second execution.
- [ ] Archive private results and sanitized links. On failure disable the local session, keep the journal and uncertainty records, and return to the existing procedure. There must be no remote effects to undo. If that invariant fails, stop and investigate before any further run.

## Handoff to #1239

| Gate | Evidence still required under the existing story |
| --- | --- |
| Refine | Agree a private, versioned export contract with Core and Viewer owners. Preserve consumers, visibility, source and lifecycle provenance. Review the [accepted design](../../../002/264/design/dependency-maps.md) and [implementation plan](../../../002/264/plan/dependency-maps-implementation-plan.md). |
| Implement after authorization | Keep the original issue, branch policy, backlog and history. Add isolated tests for the two-story missing reverse hint, direct blockers, containment, incomplete versus verified empty, missing fields, hidden intermediates, stale source and profile mismatch. Run local checks against the exact candidate in a new cycle. |
| Qualify and deliver | Qualify the private installed artifact and schema against shared D2 cases. Record compatibility, version, digest and Viewer handoff. Require independent review, authenticated CI, trusted verification, authorized integration and manual disposition. Retain Actual coverage, costs and Linked PR. |

No #1240 implementation, #1241 hosting, public release, new adoption wave, history conversion or automatic close. A local result cannot unblock #1240 by itself.

## Evidence behind the scope

[Build selection](../../1347/retro/findings.md) · [Graph continuity](../../1348/retro/findings.md) · [Operator lifecycle](../../1349/retro/findings.md) · [Fresh session](../../1350/retro/findings.md) · [Repository rehearsal](../../1351/retro/findings.md) · [Authority](../../1352/retro/findings.md) · [External attachment](../../1353/retro/findings.md) · [Receipts](../../1354/retro/findings.md) · [Freshness](../../1355/retro/findings.md)

Prior independent reviews cover the limited research findings only. This plan awaits owner review.
