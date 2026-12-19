# Installation, governance and adoption implementation plan

[Accepted specification](../design/2026-12-19-1-installation-design.md) · SHA-256 efe1ac678cd242de05a2d5a739d32a117d57fc9c5daa7dea402552607baa348f

## Delivery contract

This is a portfolio plan and a starting backlog. Retain per-story refinement, scoped tests, exact plan approval and JIT before implementation. No new epic inherits manual closeout. No pickup, PR, permission change or release follows from hydration. Keep v0 story folders on planning until authorized conversion. Insert flat sibling epics under #1 after existing 283.2 and before 285, preserving ranks and completed work. Children use 10, 20, … within a new parent. P1 holds activation, P2 foundational releases and P3 later features. Dependency numbers at epic level are hard predecessors. Require #1243 closed and an affirmative next-wave decision before starting any new epic. Children run in listed order within their epic. This conservative initial sequencing makes intermediate contracts explicit. Independent epics may run concurrently when their paths do not conflict.

Hours cover implementation, tests, documentation and review response, excluding external waits. Estimate at pickup again. If a slice cannot finish within four agent-hours, stop and split it. At eight children split a further usable increment into a new sibling epic with a letter suffix, inherited incoming edges and outgoing consumers retargeted to the final required increment. Validate the graph again. Do not squeeze estimates or defer tests. No duplicate hosting or dependency-map tickets.

### For each story

- [ ] Pin planning tip, assigned issue, installed build and literal base. Refine current interfaces before authoring changes. Treat new module names below as proposed. Core paths are relative to packages/aitm-core/src/aitm_core, GH to packages/aitm-github/src/aitm_github and Viewer to packages/aitm-viewer. Use the existing Python workspace, uv.lock and viewer web tooling. Keep releases private.
- [ ] Under the owning package tests add a focused regression named for the slice key. Run the package's focused pytest selection, e.g. uv run pytest packages/aitm-core/tests/unit -k m03_1, and observe failure. Exercise both success and refusal in the story check. Use real Git, installed binaries and process/network boundaries only in integration suites. Include recovery for durable writes. Implement the smallest passing behavior. Repeat focused tests, lint, types and affected package checks. Use the existing Viewer web build and browser checks for UI changes.
- [ ] Update operator guidance alongside behavior. Commit with the assigned issue ID, link the PR, pass required exact-head CI and independent review on the actual target, repeat after changes. Maintain configured unit floors and strict integration budget. Verify merge ancestry and record signoff, metrics, gaps and receipt before closure.
- [ ] For each epic, require exact installed release readback and a private evidence package covering source SHA, release, tests, independent review, rollback, metrics and gaps. For each epic, exercise its stated demo and a failed upgrade using the privately installed artifact outside the checkout. Verify rollback by reopening with the prior build and checking existing refs, record digests and unrelated installations. After durable publication preserve history and use a separately approved forward repair. Keep the governed release fixed while testing its successor.

## 01 and 02 • work inside #1249 before any new MVP

[Existing acceptance contract](../../../012/1243/design/self-adoption.md) and [operator checklist](../../../012/1243/plan/implementation.md) remain binding. Paths to #1243 resolve from #1 via the planning story buckets as recorded below. Preserve #1249 Dev under #1243 Dev, P1 and their historical estimates. These are remaining-work forecasts per session, not new issues, additive Actuals or retroactive changes to the original budget. Stop and reforecast on overruns. Record engagement once on #1249. The owner must accept any changed route before using it. Grok 4.7 unavailable means hold. Review is separate from approval to act.

### 01 • Disposable qualification

- [ ] Q1 · 2h. Obtain a recorded decision on superseding the old pilot for qualification only. If denied, hold. Pin starting trunk f4c112179 and obtain an explicit owner decision before using another base. Compare the seven commits ending e2f91f351 with #1257. Inventory old pilot refs and outboxes read-only. Name operators, separate credentials, recovery owner, destination and expiry. Never inherit #7/#8 waivers or network grants. No repin, manufactured trip, identity clearing, approval reuse or withdrawn procedures.
- [ ] Q2 · 4h. In tools/qualification and Core migration, isolate and test candidate archive and authority fences. Verify rejection of unrelated targets, unresolved graph and unauthenticated issuance on restored copies.
- [ ] Q3 · 4h. Requalify GH observation, protected remote acknowledgement recovery and Core child pickup from the remaining changes. Check holder, both plans and issued scope. Prove durable empty outbox across restart and stale JIT refusal. Split any new product gap for review before continuing.
- [ ] Q4 · 3h. Require exact integration CI and Grok review before merging approved corrections. Build and hash wheels from integrated trunk. Verify installed paths, both selected user and default-only configurations, all guard IDs, locked preparation under deny and the actual uv test on an exported candidate. On a cold cache stop for separately scoped and authorized preparation.
- [ ] Q5 · 4h. Extend tools/qualification/self_adoption.py and installed walk tests. Generate clean and one-fault restored runs for each of 15 ordered slots on each subject. Require 30 unique failures before Done and two positive traces. Include wrong roster both ways. Prove drift resolutions, partial write, lost acknowledgement, restart, reopen and rollback separately.
- [ ] Q6 · 3h. Rehearse end to end in isolation. Pin identical verification terms in parent descriptor and child plan. Obtain independent Grok review and separate hosted window approval. Provision a fresh approved private target with protected planning and genuine PR linkage. Prove refusal of cross-target mutations.
- [ ] Q7 · 4h. Issue and project through native operations. Qualify parent Dev before child pickup, publish scoped JIT, verify offline receipts, independent PR review, exact CI and child integration into parent. Read published terminal history and all guard results against GitHub. Parent-only delivery is not release-ready. Direct-to-default work qualifies on its own verified target.
- [ ] Q8 · 3h. Require a separate connected reviewed parent PR to default. Verify ancestry, current child evidence, release readiness, real signoff and 15-slot epic receipt. Check board readback, no pending effects, cost evidence and untouched controls. Require Grok acceptance of the sealed package. Stop on any missing proof.

### 02 • Frozen migration and activation

- [ ] F1 · 3h. Use migration/inventory.py and qualification reports to redo scope, all seven Disposition ID and meaning checks including nonterminal BLOCKED and Deferred and dependency closure after hydration. Include #1, legacy exceptions, #1167/#1166, #594/#595, prior 517-story fence and new items. Verify private archive bytes and restoration. No opaque record gains native eligibility.
- [ ] F2 · 4h. Under approved freeze pin operator, build, full source and planning tips, board, outboxes, bindings and recovery points. Back up including non-Git state. Prove disposable prediction, apply, restart replay, fault recovery and restoration. Compare exact counts, active links and training exclusions. Obtain Grok acceptance on the new manifest. Re-freeze and repeat for drift.
- [ ] F3 · 2h. Obtain a separate production grant. Drain writers and legacy jobs, prove scoped suppression and unaffected controls. Check immutable inputs immediately before effects. Abort on changed authority. Prove pre-publication restore points.
- [ ] F4 · 3h. Apply via installed expected-tip path. Independently read both stores before switching launchers and allowing only authorized writers. Restore before publication. On uncertainty retain fence, observe operation IDs and seek authorized reviewed forward recovery after publication. No blind send.
- [ ] F5 · 2h. Verify acceptance and restoration of approved writer scope. Keep #1243 through #1249 manual. Record manual signoff and close #1249 first, then separately sign off and close #1243. Archive each decision with PRs, verified merge ledger, timing, Actual coverage, known costs and explicit gaps outside frozen streams, verify GitHub and planning agreement without v0 appends to converted streams. Obtain separate owner release of next wave.

## MVP releases

The first release adds selection for already registered projects and uses an explicit hand-committed .aitm/version.toml usable in production before 04 automates initialization. Retain the current viewer component until 08 wires full launch. Use existing local numbering in 05, preserved by 07. Personal settings in 14 use the stable M03 repository registration ID shared across linked worktrees, never a story ID.

### M03 · Select verified private releases per project

Rank 283.3 under #1 · P2 · 24 agent-hours · Requires #1243

Run two worktrees and a second project on two builds. Reject an untrusted artifact and leave both pins intact.

- [ ] **M03.1 · Resolve the committed release manifest** (4h) — store/installation.py and new releases/manifest.py. Resolve exact release and schema through registered default ref or confirmed clone. Bind a stable repository registration ID across worktrees. Test local-only authority at its committed ref without a remote or network. Reject ambiguous roots, stale tips and edits.
- [ ] **M03.2 · Verify private release bundles before extraction** (4h) — releases/verify.py. Check pinned publisher via an established verifier and independently enrolled trust, component compatibility, hashes and platform. Reject bad signatures, path escapes or missing viewer assets.
- [ ] **M03.3 · Install side by side with atomic recovery** (4h) — releases/install.py. Stage a locked verified bundle under a per-release lock. Crash before rename, resume once and prove the old release remains usable.
- [ ] **M03.4 · Dispatch the matching binary from a minimal launcher** (4h) — new packages/aitm-launcher. Use a dependency-light reader for the same manifest contract. Dispatch only a verified absolute path. Test a linked planning worktree and a poisoned PATH.
- [ ] **M03.5 · Explain missing versions and require acquisition consent** (4h) — launcher diagnostics and releases/install.py. On first install require owner confirmation of distribution and publisher out of band. Exercise confirmation, refusal and rejection of checkout-supplied trust. Test absent, older, newer and mixed inventory. Offer upgrade assessment only if newer exists. Decline yields zero fetches. Revalidate after authorized installation.
- [ ] **M03.6 · Prove release parity across entry points** (4h) — setup/hooks.py and tools/qualification. Verify launcher, hooks, CI, viewer assets and agent report the same build. Simultaneous projects stay isolated while testing a successor.

### M04 · Bootstrap a configured clone through any supported agent

Rank 283.4 under #1 · P2 · 24 agent-hours · Requires M03

Open a clean clone with no tools. Discover instructions, request consent and run hooks with the pinned release. No CLI knowledge required. Restore customized files after a failed setup.

- [ ] **M04.1 · Ship immutable configuration templates** (4h) — setup/defaults.py and package resources. Load templates from the selected wheel and render complete user policy with project bindings. Missing resources stop without writing.
- [ ] **M04.2 · Select one committed project layout** (4h) — config.py and machine/profile.py. Read .aitm/user.toml and workflow.toml from one tree. Retain explicit legacy mode. Refuse mixed authority and missing tracked config. Uncommitted edits only affect previews.
- [ ] **M04.3 · Initialize tracked configuration without overwriting work** (4h) — setup/init.py and setup/journal.py. Stage manifests, README and scoped ignore changes as one reviewed set. Retry interruption without clobbering unrelated files.
- [ ] **M04.4 · Maintain agent discovery references** (4h) — setup/bootstrap.py. Generate canonical README and bounded references for supported conventions. Test repeated setup, conflicting blocks and unsupported client manual discovery. Confirm cloned metadata cannot run commands.
- [ ] **M04.5 · Bind hooks safely in a fresh clone** (4h) — setup/hooks.py and cli/doctor.py. Preserve and chain previous hooks, reject missing release, restore on failed registration and detect bypass at publication where supported. Document local limits.
- [ ] **M04.6 · Preview reset and restore user settings** (4h) — cli/setup.py and setup/adoption.py. Compare exact template and committed customizations, retain bindings and list affected work. Refuse stale approval. Restore deletion from Git and keep upgrades non-destructive. Allow safe Git restoration and reviewed equivalent resets now. Hold unassessed semantic activation until M12.

### M05 · Deliver a local epic and story with Git alone

Rank 283.5 under #1 · P2 · 28 agent-hours · Requires M04

Complete a local story into its parent then default with no network. Show the board through Core reads. Deny a hosted requirement without evidence.

- [ ] **M05.1 · Create and bind an independent planning root** (4h) — setup/init.py and store/refs.py. Create an orphan on the chosen branch with store UUID and root. Reject application ancestry, wrong bindings and name collisions.
- [ ] **M05.2 · Enforce separate source and backlog namespaces** (4h) — paths.py and store/validation.py. Write new records under .backlog only. Reject mixed trees and application merges while preserving explicit old layouts.
- [ ] **M05.3 · Serialize local publication and restore interrupted writes** (4h) — store/git_backend.py and store/publication.py. Use a local expected-tip transaction and operation IDs. Race writers and lose an acknowledgement without duplicating records. Check backup restore.
- [ ] **M05.4 · Issue a local epic and child through Core** (4h) — providers/local.py and decompose.py. Persist local IDs and edges, resolve custom branch from another worktree and reject a stale issuer.
- [ ] **M05.5 · Verify local integration against the literal target** (4h) — delivery and machine/kinds.py. Prove reviewed source ancestry at parent or default. Reject wrong base, unapproved source and unsupported hosted proof.
- [ ] **M05.6 · Close and read back a fully local delivery** (4h) — signoff.py and housekeeping. Exercise explicit local actions, evidence, reviews and durable signoff. Missing configured external assurance blocks. Verify restart and local admin caveats.
- [ ] **M05.7 · Verify shared planning protection before writes** (4h) — store/remote.py and cli/doctor.py. Verify remote identity and enforceable protection using a controlled refusal test on disposable resources. Refuse missing, stale or inconclusive authority. Local-only operation stays independent.

### M06 · Convert legacy layouts without losing history

Rank 283.6 under #1 · P2 · 20 agent-hours · Requires M05

Read the same old evidence before and after conversion. Interrupt between refs and show write refusal until verified recovery.

- [ ] **M06.1 · Inventory legacy paths and pinned evidence** (4h) — migration/inventory.py and paths.py. Classify historical paths by tree and schema. Reject ambiguous layouts, collisions and missing digests.
- [ ] **M06.2 · Build a read-only versioned path resolver** (4h) — store/objects.py and evidence.py. Resolve old events and links at original commits. Reject mismatched hashes and mixed write targets.
- [ ] **M06.3 · Prepare approved conversion and restore manifests** (4h) — migration/prepare.py. Preview both refs, ignore changes and consumers. Verify copies restore and changed tips invalidate approval.
- [ ] **M06.4 · Publish fenced layout conversion** (4h) — migration/apply.py and store/reconcile.py. Journal independent expected-tip moves. Inject a lost acknowledgement and partial publication. Resume observation only on an exact match.
- [ ] **M06.5 · Certify all readers before releasing the fence** (4h) — cli/doctor.py and tools/qualification. Replay old and new records through Core, hooks, viewer export and board tools. Prove mismatch holds and authorized forward repair.

### M07 · Keep permanent story IDs across providers

Rank 283.7 under #1 · P2 · 16 agent-hours · Requires M05

Preserve historical #443, skip reserved numbers, remap to a different provider ID and retain history across replay.

- [ ] **M07.1 · Reserve historical numbers and gaps** (4h) — models/identity.py and migration/inventory.py. Compute high water across excluded issues and PRs. Surface duplicate numbers and nonnumeric keys for explicit mapping.
- [ ] **M07.2 · Allocate permanent IDs at the authoritative tip** (4h) — graduation.py and providers/local.py. Retain 05 numbers, serialize all kinds and deduplicate repeated requests. Reject disconnected shared issuance or reuse after discard.
- [ ] **M07.3 · Maintain scoped external identity history** (4h) — models/identity.py and reducers. Bind provider, repository and opaque ID with validity history. Reject a second live claim. Replay remaps without renumbering.
- [ ] **M07.4 · Resolve relationships and metrics by internal ID** (4h) — relationships.py, metrics and cli/stories.py. Keep links and aggregates stable through detachment. Display divergent references and reject ambiguous lookups.

### M08 · Open the installed viewer for the current project

Rank 283.8 under #1 · P2 · 19 agent-hours · Requires M05

Serve two simultaneous release-specific local viewers. Ask about a filtered result and verify the agent sees the identical snapshot without any credentials.

- [ ] **M08.1 · Read consistent planning snapshots without checkout** (4h) — Viewer/src/aitm_viewer/local.py and Core read_repository.py. Resolve custom branch and capture revision plus completeness. Race a tip change and reject wrong-store data.
- [ ] **M08.2 · Package matching viewer assets in the private release** (4h) — Viewer/web/build.mjs and Viewer/pyproject.toml. Open assets outside the checkout with no Node installation. Refuse missing or mixed release assets.
- [ ] **M08.3 · Isolate project browser sessions** (4h) — Viewer/src/aitm_viewer/server.py. Bind loopback and scoped sessions. Reject cross-origin, cross-project and write requests. Refuse arbitrary paths and credential material. Test that browser access is limited to the Core snapshot with no filesystem access or exposed credentials. Close stale sessions safely.
- [ ] **M08.4 · Open or reuse the correct viewer conversationally** (3h) — Viewer/src/aitm_viewer/cli.py. Reuse only a matching project and release session. Verify two tabs, stale port cleanup and no central project enumeration.
- [ ] **M08.5 · Share filtered snapshot context with the agent** (4h) — Viewer/web/src/app.ts and viewer server. Expose authorized filter, selection and revision through Core. Show stale or partial coverage and reject mismatched sessions.

### M09 · Preview adoption of an existing project before writing

Rank 283.9 under #1 · P3 · 19 agent-hours · Requires M07

Compare four adoption scopes on a populated repository. Show a reversible hybrid mapping and invalidate approval after drift.

- [ ] **M09.1 · Inventory local activity and protections read-only** (4h) — migration/inventory.py and store/refs.py. Enumerate branches, hooks, WIP, merges and local evidence before init. Report inaccessible inputs and assert unchanged refs.
- [ ] **M09.2 · Inventory authorized GitHub history without mutation** (4h) — GH/backlog.py and GH/project.py. Page issues, PRs, fields, links and closure reasons. Handle denied pages and partial snapshots without false completeness.
- [ ] **M09.3 · Compare history scopes and identity risks** (3h) — migration/scope.py. Preview fresh, active, selected and complete counts with dependencies and exclusions. Detect dangling parents and reserved collisions.
- [ ] **M09.4 · Walk the owner through workflow and field choices** (4h) — migration/mapping.py and cli/migrate.py. Persist proposed configuration edits, backlog edits, equivalences and deferrals in a preview only. Block unmapped active states.
- [ ] **M09.5 · Seal an adoption preview with recovery steps** (4h) — migration/prepare.py. Bind source digests, decisions, gaps, proposed writes, backups and approval to a versioned manifest. Changed input requires a fresh decision.

### M10 · Adopt historical and in-flight work with defensible evidence

Rank 284.0 under #1 · P3 · 28 agent-hours · Requires M09

Import a closed issue and active PR twice. Preserve dates and blanks. Accept a valid prior review and block a stale approval.

- [ ] **M10.1 · Validate a frozen adoption batch before mutation** (4h) — migration/prepare.py and cli/migrate.py. Verify owner scope, partial reads, identities and backups. Reject tampered batches and unresolved mappings.
- [ ] **M10.2 · Capture the immutable adoption boundary** (4h) — models/evidence.py and reducers/lifecycle.py. Record original state, dates, release, policy and provenance classes. Reject fabricated transitions and later attempts to backdate gaps.
- [ ] **M10.3 · Import historical closure without reopening** (4h) — migration/kinds.py and migration/apply.py. Preserve original status, references, dates and dispositions without native claims. Report unknown dates and avoid retrospective enforcement.
- [ ] **M10.4 · Bind active work to its observed state** (4h) — migration/bindings.py and relationships.py. Retain PR, head, branch, blockers and original IDs. Reject stale heads and unresolved parent authority. Never mint an execution grant from imported text.
- [ ] **M10.5 · Credit qualifying prior reviews only** (4h) — reviews/acceptance.py and cli/review_import.py. Compare exact current scope, actor, independence, required assurance level, resolved findings and approval. Reject missing or insufficient assurance. Require fresh review on changed work and all post-adoption delivery proofs.
- [ ] **M10.6 · Handle historical data gaps in guards and reports** (4h) — housekeeping and metrics. Accept documented missing estimate only at adoption. Exclude that pair, retain actuals and disclose denominators. Reject missing new proof and blank signoff.
- [ ] **M10.7 · Recover and audit an interrupted adoption** (4h) — migration/apply.py and cli/doctor.py. Replay operation IDs, verify counts, links and historical exclusions after restart. Restore before publication or hold for reviewed forward repair.

### M11 · Synchronize an optional GitHub backlog safely

Rank 284.1 under #1 · P3 · 20 agent-hours · Requires M10

Disconnect and reconnect a project without changing AITM IDs. Detect an external edit and demonstrate both approved resolutions.

- [ ] **M11.1 · Bind approved projection fields to stable identities** (4h) — GH/project.py and GH/adoption.py. Resolve option IDs and direction from the adopted map. Refuse ambiguous names and unapproved writes.
- [ ] **M11.2 · Deliver durable projections with independent readback** (4h) — GH/backlog.py and Core store/reconcile.py. Persist intent, authenticate destination, verify effects after restart and prevent duplicate sends after timeout.
- [ ] **M11.3 · Explain drift and restore a selected projection** (4h) — GH/live_housekeeping.py and cli/sync.py. Show before-images, ask the user and recheck both sides. Reject races, absent approval and collateral edits.
- [ ] **M11.4 · Adopt validated external changes into planning** (4h) — cli/sync.py and store/publication.py. Publish only eligible authorized changes. Reject a manual Done or cost edit as delivery or accounting proof.
- [ ] **M11.5 · Detach and rebind without losing mappings** (4h) — GH/adoption.py and tools/qualification. Quiesce pending writes, retain old references, operate locally then bind a new target. Refuse replay against the former account.

### M12 · Version committed governance and explain its impact

Rank 284.2 under #1 · P3 · 20 agent-hours · Requires M04

Compare a label change, a changed guard and a revert. Show exactly which stories need attention without rewriting their histories.

- [ ] **M12.1 · Fingerprint effective configuration inputs** (4h) — config.py and machine/profile.py. Include workflow, component implementations and action bindings in canonical input set. Reject missing implementation pins and detect unchanged names with changed code.
- [ ] **M12.2 · Register accepted configuration revisions once** (4h) — models/config.py and reducers. Record sequence, governing SHA and digest with distinct release and schema fields. Skip unrelated commits, deduplicate racing registrations and preserve reverts.
- [ ] **M12.3 · Stamp operations and detect outdated clients** (4h) — events.py and store/gate.py. Preserve created, governing and validated versions. Reject stale publication and uncommitted authority. Read older events without invented stamps.
- [ ] **M12.4 · Classify changes by affected evidence** (4h) — machine/obligations.py and new config_impact.py. Trace field, test, state, guard and action dependencies. Prove a label preserves approvals and unknown effects hold.
- [ ] **M12.5 · Present an impact report before adoption** (4h) — cli/setup.py and migration/inventory.py. List records, reasons, work estimates and recovery per change. Reject stale previews. Allow proven compatible adoption only and fence unresolved work.

### M13 · Reconcile active stories and supplement history

Rank 284.3 under #1 · P3 · 20 agent-hours · Requires M12, M10

Exercise a changed runner during Dev, a removed state and two successive policy changes. Carry forward unrelated proof and explain every hold.

- [ ] **M13.1 · Classify story readiness at the adoption boundary** (4h) — config_impact.py and machine/guards.py. Separate unaffected, compatible, supplement, reverify, reapprove, state move and blocked. Unknown dependencies cannot pass.
- [ ] **M13.2 · Preserve unrelated approvals while renewing proof** (4h) — reviews/acceptance.py and verification/guards.py. Demonstrate scoped renewal on synthetic pilot conflict. Retain attempt costs and reject stale test evidence or materially changed plan entries.
- [ ] **M13.3 · Handle removed states through authorized routes** (4h) — machine/transitions.py and cli/lifecycle.py. Preview the legal target and require explicit decision and normal admission. Refuse active interruption without a contract and keep history intact.
- [ ] **M13.4 · Resume incremental validation across competing changes** (4h) — store/gate.py and store/reconcile.py. Recheck before advancement, invalidate stale approvals and checkpoints on a second adoption or revert. Race an active writer and restart safely.
- [ ] **M13.5 · Supplement closed records without changing verdicts** (4h) — migration/inventory.py and metrics. Append scoped verified facts, report partial evidence and analysis denominators. Preserve original outcomes and reject guessed data or duplicate supplements.

### M14 · Collaborate across providers without vendor preferences

Rank 284.4 under #1 · P3 · 23 agent-hours · Requires M04

Use one provider alone, introduce another through conversation, request a review and replay an unattended tie without weakening XPR.

- [ ] **M14.1 · Resolve private preferences without altering policy** (3h) — new collaboration/preferences.py. Merge machine defaults with sparse M03 repository-registration overrides outside Git. Reject role presets, credentials and governance overrides.
- [ ] **M14.2 · Discover providers through user introductions** (4h) — collaboration/inventory.py and cli/dispatch.py. Record each introduced provider once without machine scanning. Preserve history on unavailability and ask before using an unknown collaborator.
- [ ] **M14.3 · Record actual participation and model usage** (4h) — models/evidence.py and usage.py. Separate harness, model provider, model and role per engagement. Record costs and preserve unknowns and receipts. Deduplicate resumed observations.
- [ ] **M14.4 · Enforce independent review eligibility** (4h) — reviews/acceptance.py and collaboration/eligibility.py. Test same provider across models and harnesses, undisclosed identity and independent sessions. Permit only qualifying assurance. No silent downgrade.
- [ ] **M14.5 · Support named collaboration and waiting reviewers** (4h) — collaboration/session.py and cli/review_turns.py. Use engaging agent as primary unless asked to wait or review. Ask when only one known and unnamed. Respect explicit targets, bound consent and expiry. Test handoff with no grant transfer.
- [ ] **M14.6 · Select eligible unattended collaborators reproducibly** (4h) — collaboration/selection.py. Filter by capability, independence, availability and authorization. Rank eligible providers by collaboration engagement count regardless of outcome then by most recent collaboration. Resolve exact ties by stable ID. Pause on no eligible choice. Ignore price and effectiveness.

### M15 · Coordinate approved upgrades across selected projects

Rank 284.5 under #1 · P3 · 19 agent-hours · Requires M13, M06

Upgrade one of two projects sharing binaries. Interrupt a group upgrade, then resume only authorized outstanding projects.

- [ ] **M15.1 · Inventory an explicit upgrade set** (3h) — releases/manifest.py and cli/doctor.py. Deduplicate worktrees by M03 registration ID. No machine-global floating release. Exclude unspecified repositories, detect unavailable versions and preserve independent pins.
- [ ] **M15.2 · Compare release compatibility per repository** (4h) — releases/compatibility.py and config_impact.py. Report defaults, custom extensions, schemas, pending stories and recovery cost. Block incompatible downgrades and unknown dependency changes.
- [ ] **M15.3 · Approve individual pin and migration proposals** (4h) — cli/setup.py and migration/prepare.py. Preview user-preserving diffs. Bind approval to projects, commits, target artifacts and expiration. Decline and drift are write-free.
- [ ] **M15.4 · Apply reviewed upgrades independently** (4h) — releases/upgrade.py and setup/journal.py. Stage exact releases with consent, update governing pins through reviewed commits and verify hooks and viewer before lifting holds. Never mutate unrelated projects.
- [ ] **M15.5 · Report and resume partial group upgrades** (4h) — releases/upgrade.py and tools/qualification. Record verified outcomes per project. Simulate failure after one publication. Recheck before resumption, preserve working versions and avoid duplicate changes.
