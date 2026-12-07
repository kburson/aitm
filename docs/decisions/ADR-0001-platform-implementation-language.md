# ADR-0001: Implementation language checkpoint before M3

**Status:** Proposed
**Date:** 2026-12-03
**Deciders:** Kendrick Burson (project owner)
**Reopens:** Architecture Goal 5 and the Stack section of the accepted
[#1 architecture](../../.aitm/stories/000/1/design/architecture.md). Does not change the
accepted [master plan](../../.aitm/stories/000/1/plan/master-plan.md) for M1.
**Related:** [Legacy JS vs Python rewrite comparison](../js-vs-python-platform-comparison.md) ·
[Legacy SDLC analysis](../ai-task-manager-sdlc-analysis.md)

## Context

### Accepted decisions this ADR builds on

The #1 architecture (SAR/SPR/XPR) and master plan (SAR) already settle:

- **Authority.** Git on an isolated `planning` branch owns story data. The backlog
  service and the SQLite index are projections.
- **The core never calls a model.** Agents reason in their harness and record
  results through core commands (Goal 4: no lab SDK dependency).
- **The CLI is the universal floor** that agents call. MCP is an optional typed
  front end over the same core functions.
- **Hooks are backstops** that record, warn and optionally deny. Correctness
  never depends on a hook being installed, trusted or firing. Correctness
  comes from core guards, evidence receipts and the six planning-branch
  protection layers.
- **Harness integration is M3** (`aitm-harness`): shared skills, one hook
  entrypoint with per-harness envelope translators contract-tested against
  recorded payloads, and an optional MCP server. Claude first, then Codex, then Grok.
- **Packages:** core plus extensions (`aitm-github`, `aitm-harness`,
  `aitm-agents`, `aitm-peer-review`, `aitm-viewer`, `aitm-rubric`), and the TIA
  (#492) and Agent Cost Capture (#493) packages.
- **Stack:** Python 3.13, uv, Pydantic v2, Typer. TypeScript only for the viewer.
  No Node at runtime. Adopters need `uv`, `git`, `gh`.
- **Goal 5:** "Small and learnable. Clear modern Python the owner can learn from",
  with a `docs/learn/` tutorial per milestone.

### Where delivery stands

M1 (core, #2) is planned as 22 mini-epics, 110 children and 386.5 agent-hours.
**14 mini-epics are done** (#470–#483). #484 is in Develop. #485–#491 are Ready
for Plan, about 124 planned hours plus the rest of #484. Epic #1 work is paused
while the test-automation refactor finishes. M2–M8, #492 and #493 are in
Backlog. Even a complete M1 is only the core.

### New owner inputs (2026-12-03)

1. People interact only through chat in a native harness. Agents call AITM, so
   AITM does not drive agents. This is consistent with the architecture.
2. **Open source adoption on macOS, Linux and Windows.** C5 qualifies only macOS
   and Linux. The `aitm-usage` native monitor has no Windows watcher.
3. **The owner wants to learn Go as well as Python.** Go is a learning goal, not
   only a cost.
4. Codex hooks use their own format (`.codex/hooks.json` or `[hooks]` in
   `config.toml`), events (`PermissionRequest`, `SubagentStart`, `SessionEnd`,
   …), payloads and trust review. This confirms the per-harness translator
   design.

### Measurements (project Mac, 2026-12-03)

| Path | Wall time per call | Notes |
|---|---|---|
| Python `aitm --help` (3.13, Typer) | ~190 ms, 45 MB RSS | `aitm_core.cli.app` import is only ~28 ms; most cost is interpreter and entry-point startup |
| Legacy JS `bash-guard.mjs` PreToolUse | ~100 ms | bare `node -e 0` is 30 ms |
| Go binary | 2–10 ms typical | not measured here |

Hooks are backstops, but a *denying* PreToolUse backstop still runs on every
matching tool call. Its latency is a user-experience cost even though it is not
a correctness dependency.

## Decision (proposed)

1. **M1 continues in Python as planned.** No change to M1 scope, order or stack.
2. **Hold a language checkpoint before M3's section design is accepted.** M3
   creates the hook entrypoint, translators and MCP server, the components most
   sensitive to startup time, install friction and Windows. Decide there using
   the criteria below, not now.
3. **Build toward a language-neutral conformance suite during M1.** Tag tests
   whose assertions are externally observable: CLI `--json` results, store
   files and events, and later recorded hook payloads and MCP calls. Any
   implementation can then be verified against the Python reference.
4. **Run a non-shipping Go learning spike off the M1 critical path.** It takes
   one recorded hook payload to a deny or allow decision and serves one
   read-only MCP tool over a fixture store. It produces measured data for the
   checkpoint and starts the Go learning track.
5. **Propose master-plan amendments** for Windows qualification, a hook latency
   budget and a distribution route (see the companion comparison).

## Options at the checkpoint

### Option A: Python throughout (accepted architecture)

| Dimension | Assessment |
|---|---|
| Delivery cost | Lowest: no port |
| Hook latency | ~190 ms today. Reducible with a thin hook entrypoint that imports no Typer or Pydantic, lazy imports (3.15, PEP 810) and measurement |
| Windows | Possible via `uv`. Needs C5 and full-install qualification added; native usage monitor stays macOS and Linux |
| Install | `uv tool install` / `uvx`; or a single bootstrapping binary (for example PyApp) that provisions its own Python |
| Tamper resistance | Adequate. `uv tool install` places code outside the workspace; core guards and evidence carry correctness |
| Learning | Python only |

### Option B: Port to Go after M1, with Python as the reference

| Dimension | Assessment |
|---|---|
| Delivery cost | High. Port of a ~38k-line core, though fully specified by accepted designs, the legacy rule catalog and the conformance suite |
| Hook latency | Excellent |
| Windows | Excellent. One cross-compiled binary |
| Install | One binary through GitHub Releases, Homebrew, Scoop/winget and npm/PyPI wrapper packages |
| Tamper resistance | Strong. Compiled and checksum-verifiable |
| Learning | Python (M1 and reference) **and** Go (port). A well-specified system is a good vehicle for learning a second language |

Risks: two implementations in flight. Pydantic-equivalent schema work in Go.
The extension API (Python entry points) must be redesigned, for example as
subprocess or plugin protocols. Tutorials for both languages.

### Option C: Go harness edge (hooks, MCP, installer) over a Python core

Fast hooks for simple denials, but adopters get two runtimes. Any hook decision
that needs core state calls into Python, which loses the latency win.
**Not recommended** unless the Python core ships bundled inside the Go
distribution.

### Option D: TypeScript

Conflicts with the accepted "no Node at runtime" decision and offers neither the
learning goal nor the latency or Windows advantages of Go. The legacy JS repo
stays a behavioral reference and M7 import source. **Not recommended.**

## Checkpoint criteria

| Criterion | Proposed threshold | Evidence |
|---|---|---|
| Hook backstop latency | p95 < 50 ms on macOS, Linux, Windows | Thin Python entrypoint vs Go spike, same payload fixtures |
| Windows parity | Core lifecycle, hooks and install pass on Windows | CI lane plus fresh-install test |
| Install | One command, no preinstalled language runtime beyond `git` and `gh` | Fresh-machine scripts per OS |
| Conformance coverage | Externally observable M1 behavior covered by tagged tests | Suite report against the Python reference |
| Cost | Port hours vs. M2–M8 hours, from #2 actuals | Rubric and estimate data |
| Learning | Owner's Python and Go learning goals for the next phase | Owner statement |

If Python meets the latency, Windows and install thresholds after mitigation,
choose A, possibly with Go used for a scoped component. If it does not, or the
owner weighs the Go learning goal above the port cost, choose B.

## Consequences

**Easier:** M1 proceeds without disruption. The checkpoint decision rests on
measurements. The conformance suite has value under every option. The Go
learning track starts without risking delivery.

**Harder:** a later port, if chosen, delays M2–M8. Conformance tagging adds
small overhead to M1 tests. Windows qualification adds CI cost.

**Revisit if:** M1 slips substantially (decide earlier); a lab ships a Go Agent
SDK or AITM must drive agents in-process (favors Python or TypeScript); or
Python 3.15 lazy imports alone meet the latency budget.

## Action items

1. [ ] Owner decision: accept this checkpoint approach and amend Goal 5 to
   "Python and Go learning goals".
2. [ ] Add tagging guidance for conformance-candidate tests to the test-suite
   refactor (coordinate with the in-flight Codex work; no mid-refactor churn).
3. [x] Draft master-plan amendments: Windows in C5 and the full-install gate,
   hook latency budget, distribution route. See the
   [amendment draft](../../.aitm/stories/000/1/plan/2026-12-04-master-plan-amendment-draft.md)
   (MPA-1 to MPA-8, awaiting owner decisions).
4. [ ] Go learning spike (non-shipping): recorded-payload hook decision and one
   read-only MCP tool; measure p95 on three OSes.
5. [ ] Schedule the checkpoint as an entry criterion of M3 section design.

## Sources

- Codex hooks: https://developers.openai.com/codex/hooks
- Claude Code setup (native installer): https://code.claude.com/docs/en/setup.md
- Claude Agent SDK (Python/TS only): https://code.claude.com/docs/en/agent-sdk/overview
- Grok Build: https://x.ai/news/grok-build-cli
- MCP SDK tiers (Go Tier 1): https://modelcontextprotocol.io/docs/2026-07-28/sdk.md
