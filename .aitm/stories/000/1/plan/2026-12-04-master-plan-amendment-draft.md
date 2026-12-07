# Master plan amendment draft: platform reach, harness latency and learning

Draft for owner discussion · December 4, 2026 · not accepted

## Purpose

This draft turns the proposals in [ADR-0001: language checkpoint before M3](../../../../../docs/decisions/ADR-0001-platform-implementation-language.md) and section 4 of the [legacy and rewrite comparison](../../../../../docs/js-vs-python-platform-comparison.md) into concrete edits to the accepted [master plan](master-plan.md). Each amendment quotes the current text, gives the replacement, and states its effect on delivery.

The edits respond to owner inputs from 2026-12-03:

- AITM is a toolkit that agents call from a native harness.
- Open-source adopters must be able to install it on macOS, Linux and Windows.
- The owner wants to learn Go as well as Python.

None of the edits changes M1 scope, order or stack. They add qualification evidence to the not-yet-planned #491, add entry criteria and leaves to M3, and widen the learning record.

Two of the amendments also need a matching edit to the accepted [architecture](../design/architecture.md): Goal 5 and the Stack section. Those edits are listed under "Companion architecture edits" and are reviewed with the architecture, not here.

## Summary

| ID | Amendment | Master plan sections touched | Delivery effect |
| --- | --- | --- | --- |
| MPA-1 | Windows qualification | C5; full-install gate | Adds a Windows lane to #491 before its plan; widens the full-install gate |
| MPA-2 | Hook backstop latency budget | M3 row; C5 | New M3 acceptance threshold; C5 records a CLI start-up baseline (no threshold) |
| MPA-3 | Distribution route | Full-install gate; open choices | New open choice. The gate requires a one-command install |
| MPA-4 | Language checkpoint before M3 | Dependencies; open choices | M3 section design cannot be accepted until ADR-0001's checkpoint is decided. M2 is unaffected |
| MPA-5 | Conformance suite | C5; dependencies | Small M1 tagging overhead after the test refactor; suite report at C5 |
| MPA-6 | Legacy guard → backstop inventory | M3 row | One M3 leaf |
| MPA-7 | Go learning track | Learning gate | One or two non-shipping spike leaves under #1, off the critical path |
| MPA-8 | Guidance budgets and report export | M3 row; M6 row | Names two partially covered legacy capabilities in existing sections |

## MPA-1: Windows qualification

**Current (C5):**
> Build/install released 0.x core in disposable macOS and Linux repositories with declared capability probes; …

**Proposed (C5):**
> Build/install released 0.x core in disposable macOS, Linux and Windows repositories with declared capability probes; …

**Current (full-install product gate):**
> … prove a fresh install resolves dependencies, discovers every entry point, enables/configures the complete supported extension set, and runs an integrated smoke workflow without Node at user runtime.

**Proposed (full-install product gate):**
> … prove, on fresh macOS, Linux and Windows machines, that an install resolves dependencies, discovers every entry point, enables/configures the complete supported extension set, and runs an integrated smoke workflow without Node at user runtime. Per-OS capability gaps are recorded, not silently dropped.

**Add after the C5 row:**
> Native usage monitoring in `aitm-usage` remains macOS and Linux only. Portable effort reports must work on all three operating systems. Windows OS containment that is unavailable is reported under C5's existing rule ("visible, not silently downgraded").

**Rationale.** Open-source adoption needs Windows. Today C5 qualifies only macOS and Linux, so a Windows defect would first surface at the full-install gate, after M2–M8. Qualifying the core early catches path, line-ending, process-spawn and file-locking differences while the store and CAS writer are still small.

**Effect.** #491 is Ready for Plan, so its plan can include a Windows CI lane and a fresh-install check without replanning delivered work. Size these in #491's plan, not here. Earlier mini-epics are not reopened: Windows defects found by the new lane become ordinary defect stories.

## MPA-2: Hook backstop latency budget

**Current (M3 row):**
> Claude Code first, then Codex, then Grok: skills, recorded-payload translator contract tests, optional MCP over core functions. Trusted activity coverage must be demonstrated; missing/duplicate/untrusted hooks cannot break correctness. No model calls from core.

**Proposed (M3 row, append):**
> A denying hook backstop meets a p95 wall-time budget below 50 ms per invocation on macOS, Linux and Windows. It is measured on the same recorded payload fixtures as the translator contract tests, on reference machines named in the section design. A hook that exceeds the budget is not shipped as a default-on denying backstop. It may ship as opt-in, or as a record-only hook, with the measurement disclosed.

**Add to C5:**
> Record cold-start p50/p95 wall time and peak RSS for `aitm --help` and one read-only `--json` command on each qualified OS. This is baseline evidence for the ADR-0001 checkpoint, not a release threshold.

**Rationale.** Hooks are backstops, not correctness dependencies, but a denying PreToolUse hook runs on every matching tool call. Every agent session pays its latency. Measured on the project Mac (2026-12-03), the Python CLI took about 190 ms and the legacy JS bash guard about 100 ms. The architecture already ruled out a two-process hook (Node, then Python) for this reason ([transcript](../attachments/transcript.md)). The budget makes the requirement testable, and holds whichever language M3 uses.

**Effect.** M3 gets a measurable acceptance criterion. The C5 baseline adds a few minutes to qualification and gives the checkpoint data.

## MPA-3: Distribution route

**Current (package naming):**
> … The full-install distribution name remains unresolved; CLI stays `aitm`.

**Proposed (package naming, append):**
> The distribution route is also unresolved. The full-install gate requires one documented install command per OS that needs no preinstalled language runtime beyond `git` and `gh`. The candidates are `uv tool install`/`uvx` with a bootstrap step, a self-provisioning binary (for example PyApp), or a native binary if ADR-0001 selects Go. Select the route at the ADR-0001 checkpoint and confirm it at the full-install gate.

**Add row to open choices:**

| Choice | Owner / effect on delivery |
| --- | --- |
| Distribution route and install command per OS | Owner, at the ADR-0001 checkpoint. Does not block M1; C5 continues to qualify the released wheel. Blocks the full-install gate. |

**Rationale.** Today adopters need `uv`, `git` and `gh`, and the full-install gate only tests resolution and discovery. Adopters are most likely to drop the tool at install time, especially on Windows.

**Effect.** No M1 change. This needs the companion Stack edit below.

## MPA-4: Language checkpoint before M3

**Add to dependencies and independent work:**
> M3 section design may be drafted under the brainstorm rule, but it is not accepted until the owner records the ADR-0001 language checkpoint decision. The checkpoint uses C5's baseline (MPA-2), the Windows results (MPA-1), the conformance report (MPA-5), the Go spike measurements (MPA-7) and #2's actual hours. M2 continues against frozen M1 contracts regardless of the outcome. If the owner chooses a port, a port section epic is graduated under #1 with its own design, plan and conformance acceptance. It does not reopen delivered M1 evidence.

**Add row to open choices:**

| Choice | Owner / effect on delivery |
| --- | --- |
| Implementation language for M3 onward (ADR-0001 options A–D) | Owner, before M3 section design acceptance. M1 stays Python; M2 unaffected. |

**Rationale.** M3 creates the hook entrypoint, translators, MCP server and installer path. Those are the components most sensitive to start-up time, Windows support and install friction. If the language is decided after M3 is built, M3 is rebuilt or the checkpoint is skipped.

**Effect.** One added entry criterion on M3. No calendar commitment.

## MPA-5: Conformance suite

**Add to dependencies and independent work:**
> After the in-flight test-automation refactor lands, tests whose assertions are externally observable carry a conformance-candidate tag. Such assertions cover CLI `--json` results, store files and events, and exit codes. M3 adds recorded hook payloads and MCP calls. New tests are tagged at authoring time. Existing tests are tagged opportunistically, with no dedicated retagging stories during M1.

**Add to C5:**
> Run the conformance-candidate subset black-box against the installed released package on each qualified OS, and record its coverage of the core design's acceptance matrix.

**Rationale.** The suite lets behavior outlive any one implementation and makes the checkpoint's port-cost estimate measurable. It is also useful under option A, as release qualification against the installed wheel rather than the source tree.

**Effect.** Small authoring overhead. The C5 run reuses the C5 install fixtures.

## MPA-6: Legacy guard → backstop inventory

**Proposed (M3 row, append):**
> The M3 section design includes an inventory leaf. It assigns each legacy JS hook guard one disposition: keep as a deny backstop, move to a core guard, or drop with a reason. The guards are bash, `gh` edit, project board, worktree binding, blast radius, agent and activity. Kept backstops cover the architecture's protection layer 4 (deny agents' checkout, PR and merge commands) in all three harnesses.

**Rationale.** Much of the anti-jailbreak value is in denying raw `git`/`gh` bypasses. The legacy tool had these guards. The plan has no story that decides which of them survive.

**Effect.** One M3 leaf of at most four hours. This leaf feeds MPA-2's fixture set.

## MPA-7: Go learning track

**Current (learning gate):**
> Each milestone ends with a trunk `docs/learn/` tutorial from its delivered code, plus short library-choice rationale. … Retros capture Python concepts and planning lessons.

**Proposed (learning gate):**
> Each milestone ends with a trunk `docs/learn/` tutorial from its delivered code, plus short library-choice rationale. … Retros capture the language concepts introduced (Python, and Go where Go code is delivered) and planning lessons. A non-shipping Go spike under #1 builds a recorded-payload hook decision (deny/allow) and one read-only MCP tool over a fixture store. It measures p95 on all three operating systems and publishes a `docs/learn/go/` tutorial. The spike runs off the M1 critical path, uses deliverable review, and is never installed by a consumer.

**Rationale.** Owner goal. The spike also supplies the Go side of the MPA-2 comparison, so the checkpoint compares measurements rather than estimates.

**Effect.** One or two spike leaves of at most four hours each, graduated under #1 when the owner chooses. No M1 dependency in either direction.

## MPA-8: Guidance budgets and report export

**Proposed (M3 row, append):**
> Skills and workflow directives declare a context budget. M3 measures the delivered guidance against it per harness.

**Proposed (M6 row, append):**
> Include a portable stakeholder report export (time, cost, bumps, outcomes) alongside the viewer pages.

**Rationale.** The legacy tool had JIT skill loading with measured context-word budgets, and ROI/value PDF reports. Both are only partly covered today.

**Effect.** Acceptance wording only. Sizing belongs to each section's plan.

## Companion architecture edits (reviewed separately)

| Section | Current | Proposed |
| --- | --- | --- |
| Goal 5 | "Small and learnable. Clear modern Python the owner can learn from; a core plus independent extensions." | "Small and learnable. Clear modern code the owner can learn from, Python first and Go where ADR-0001 places it; a core plus independent extensions." |
| Stack | "Users need `uv`, `git` and `gh`; no Node at runtime." | "Users need `git` and `gh` plus one documented install command per OS (see the master plan's distribution route); no Node at runtime." |
| Open at the architecture level | (none) | "Implementation language for harness-facing components (ADR-0001 checkpoint)." |

## Acceptance route

The master plan was accepted at SAR alone. This draft proposes the same level for these amendments: a SAR on the amended master plan after the owner selects which amendments to keep. The architecture edits follow the architecture's own review depth. Both accepted documents change only after their reviews, and this draft never changes them.

## Owner decisions requested

1. Keep, change or drop each of MPA-1 through MPA-8.
2. Confirm the 50 ms p95 threshold and the three-OS scope for MPA-2.
3. Confirm that MPA-1's Windows lane goes into #491's plan now, before #491 leaves Ready for Plan.
4. Choose when to graduate the Go spike (MPA-7).
