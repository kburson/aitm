# AITM: legacy JS, the Python rewrite, and the master plan

**Date:** 2026-12-03
**Purpose:** Compare where the legacy JavaScript `ai-task-manager` stopped with
where the Python `aitm` rewrite stands against its accepted
[architecture](../.aitm/stories/000/1/design/architecture.md) and
[master plan](../.aitm/stories/000/1/plan/master-plan.md). Identify what the
master plan already absorbs from the legacy tool, what it doesn't yet cover,
and the new owner goals that need plan amendments.
**Companion:** [ADR-0001: language checkpoint before M3](decisions/ADR-0001-platform-implementation-language.md) ·
[Legacy SDLC analysis](ai-task-manager-sdlc-analysis.md)

## 1. Snapshot

| | Legacy JS `ai-task-manager` | Python `aitm` today | Accepted plan for `aitm` |
|---|---|---|---|
| Active | 2026-04-25 → 2026-11-08 (`c8b64b6b2`) | 2026-11-08 → present; epic #1 paused for the test-automation refactor | M0–M8 milestone map, no calendar commitment |
| Commits | 2,833 | 871 (trunk) | — |
| Size | ~199k non-test `.mjs` lines; 1,383 test files | Core ~37.6k src / ~40.4k test lines (140 test files); `aitm-usage` ~39.8k src | M1 core: 22 mini-epics, 110 children, 386.5 agent-hours |
| Runtime | Node ≥ 24, `gh`, `jq`, POSIX shell hooks | Python 3.13, `uv`, `git`, `gh` | Same; TypeScript only for the viewer; no Node at runtime |
| Agent interface | `/task <verb>` skill (≈50 verbs) + Claude, Codex and Grok adapters | Typer CLI (≈41 commands, `--json`) | M3: shared skill, hook translators per harness, optional MCP over the same core functions |
| Harness hooks | 7 events for Claude and Codex as enforcement; Grok wire adapter | Git hooks only (pre-commit, pre-merge-commit, pre-push) | M3: one hook entrypoint; hooks are **backstops**, never required for correctness |
| Workflow | Hard-coded 8 states; 54 guard/action registrations | Configured workflow engine (`machine/` profiles, guards, actions, obligations) | Amendment draft: TOML-defined N-state workflow; default Backlog → Design → Refine → Ready for Plan → Plan → Dev ⇄ Review → Done |
| Authority | GitHub issues and comments (legacy ADR 0002) | Git `planning` branch: append-only `events.jsonl`, single writer per file, generated views, rebuildable SQLite index | **Decided:** git owns the data; the backlog service is a sparse projection (M2) |
| Correctness model | Guards in hooks and issue-body markers; 11 `heal-*` repair scripts | Core guards plus exact-content evidence receipts | Six planning-branch protection layers; enforce/advisory modes; "the tool is never the reason a story can't close" |
| Telemetry | Timing-log comment; context-word counts; ROI/value PDF reports | `aitm-usage` collector and portable effort reports | #493 Agent Cost Capture; M6 viewer; M8 rubric |
| Planning corpus | GitHub issues #1–#2169 | 449 stories in `.aitm/stories` (306 done) | M7 history import of the legacy corpus |

## 2. Where the rewrite stands

### M1 core (#2): 14 of 22 mini-epics done

| Status | Mini-epics |
|---|---|
| Done | #470 Records and reducers · #471 Legacy rule and policy qualification · #472 Trusted Git story store · #473 Extension contracts · #474 Readback and publication recovery · #475 Installation and worktree binding · #476 Intake, numbering, graduation · #477 Design and plan review evidence · #478 Planning and pickup evidence · #479 Configured state transitions · #480 Attempt control · #481 Managed local verification · #482 Source review, delivery, sign-off · #483 Durable actions and extension composition |
| Develop | #484 Installed lifecycle guards and recovery |
| Ready for Plan | #485 Managed branch and draft resources · #486 Legacy adoption and workflow cutover · #487 Installed local lifecycle and evidence · #488 Concurrency and recovery qualification · #489 Governed PR delivery decisions · #490 Installed hosted delivery composition · #491 Core packaging and release qualification |

Remaining M1 effort is about 124 planned hours for #485–#491, plus the rest of
#484. M1 exits through checkpoints C1–C6. C5 is the released package and C6 is
authorized adoption on aitm itself.

### After M1 (all Backlog)

| Milestone | Epic | Depends on |
|---|---|---|
| M2 GitHub provider and first hosted delivery | #524 | M1 released |
| M3 Harness integration (skills, hooks, MCP) | not yet graduated | M1 CLI and activity contract |
| M4 Peer review | not yet graduated | M1 import contracts; M3 for adapters |
| M5 Agents (researcher, planner, plan reviewer) | not yet graduated | M3; M4 |
| M6 Viewer | #247 | M1 index; M2 for hosted links |
| M7 History import | #522 | M1 migration; M2 |
| M8 Estimation rubric | #523 | M1 events; M7 corpus |
| Packages | #492 TIA · #493 Agent Cost Capture | — |

## 3. Legacy capabilities mapped to the master plan

| Legacy JS capability | Where the plan absorbs it | Coverage |
|---|---|---|
| 8-state machine, guards, resident actions | #471 rule catalog (done); #479 configured transitions (done); #484 installed guards | ✅ Planned and largely delivered |
| Stateless cursor and recovery semantics | #474, #480, #488 | ✅ |
| Exact-HEAD verification receipts | #481, #482 | ✅ |
| Governed PR delivery (where the JS repo stopped) | #489, #490 | ✅ Ready for Plan |
| Guard family: bash, `gh` edit, project board, worktree binding, blast radius, agent, activity | Core guards (#484) plus M3 hook backstops | ⚠️ Partial: no story yet inventories which legacy hook guards become M3 deny backstops |
| Multi-harness adapters (Claude, Codex, Grok) | M3 translators with recorded-payload contract tests | ✅ Planned; Codex's distinct hook format confirms the design |
| JIT skill loader and guidance context budgets | M3 skills; configured-workflow directives | ⚠️ Partial: guidance budget measurement not named in M3 |
| Timing log and context words | Core timing (M1); #493 cost capture | ✅ |
| ROI/value reports | M6 viewer (time, cost, bumps) | ⚠️ Partial: stakeholder report export not named |
| Issue corpus | M7 history import | ✅ |
| `install` / `init` / `doctor` / manifest flow | Core `init` and doctor; full-install product gate | ✅ |
| Peer review integration | M4 | ✅ |

### Lessons the plan already encodes
- Issue body as database → git authority, single-writer surfaces, generated views.
- Repair-script sprawl → "the tool is never the reason a story can't close" and
  forward-only repair.
- Required human gates → agent sign-off with a retrospective; no routine human gate.
- Hard-coded topology → configured workflow.

## 4. Gaps in the master plan against the new owner goals

Drafted as concrete edits in the
[master plan amendment draft](../.aitm/stories/000/1/plan/2026-12-04-master-plan-amendment-draft.md).

| Gap | Why it matters now | Proposed amendment |
|---|---|---|
| **Windows** | Open-source adoption target is macOS, Linux and Windows. C5 qualifies only macOS and Linux. The `aitm-usage` native monitor has no Windows watcher | Add Windows to C5 and the full-install gate for core and harness. Declare native usage monitoring macOS and Linux only, with portable reports everywhere |
| **Hook latency budget** | A denying backstop runs on every matching tool call. Python CLI startup is ~190 ms; the legacy JS guard is ~100 ms | Add a p95 budget (proposed < 50 ms) to M3 acceptance, with a thin entrypoint that imports no Typer or Pydantic |
| **Distribution route** | Adopters currently need `uv`, `git` and `gh`. The meta-package name is unresolved | Choose between `uv tool install`/`uvx`, a self-provisioning binary (for example PyApp), or a Go binary (ADR-0001) at the full-install gate |
| **Legacy guard → backstop inventory** | Anti-jailbreak value depends on denying raw `git`/`gh` bypasses in all three harnesses | Add an M3 leaf: map each legacy hook guard to keep (deny backstop), move to a core guard, or drop |
| **Go learning track** | Owner goal (2026-12-03) | ADR-0001: non-shipping Go spike off the critical path, plus the language checkpoint before M3 |
| **Conformance suite** | Lets behavior outlive any one implementation and keeps test discipline portable | Tag externally observable tests during the test refactor; formalize the suite before the M3 checkpoint |

## 5. Suggested sequencing (within the master plan)

1. Finish the test-automation refactor (Codex, in flight). Add conformance
   tagging guidance only after it lands, to avoid churn.
2. Resume epic #1: finish #484, then #485–#491 in ledger order, through C5 and C6.
3. In parallel and off the critical path, run the Go learning spike (ADR-0001
   action item 4).
4. Draft the master-plan amendments from section 4 for owner review.
5. Hold the ADR-0001 language checkpoint as an entry criterion of M3 section
   design. M2 (GitHub) can proceed against frozen M1 contracts either way.
6. M3 → M8 per the master plan's dependency rules.
