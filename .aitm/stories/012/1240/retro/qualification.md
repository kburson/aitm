# Private Viewer dependency maps · #1240

[PR #1376](https://github.com/kburson/aitm/pull/1376) · [Integration](https://github.com/kburson/aitm/commit/655bf31208b8a0a49a3d322c9f0647dc35345724) · [Agent Cost](agent-cost.md)

## Scope and results

- #1372. Used the [#1239 integrated private build](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1239/retro/qualification.md) after checking its manifest, wheel and schema SHA-256 pins. The wheel digest is checked at installation and the schema on each read. The installed local advisory command targets the original #1239 identity and Core units. No receipts transferred. Installed Core admitted the D2 inputs and both projections matched all expected outcomes. The Viewer workflow rebuilds pinned Core for parity. Product TypeScript stays directly under web/src for the repository file checks.
- #1373. Tests cover shared nodes, declared one-hop traversal, collapse and filtering, restored shortcuts and hidden paths without an invented edge.
- #1374. Chrome exercised an installed local server with six synthetic native streams. Pointer and keyboard selection, four reduced arrows, shortest audit path, navigation, branch focus recovery, text view, nested map, authorized link and details below the graph at 375 px passed. A narrow layout check exposed ambiguous wrapping. The revised layers stay together with local scrolling.
- #1375. Refresh cases include supersession, retained or removed selection, lifecycle changes, stale provenance, authorization changes, cycles and revocation. The browser repeated the pinned read and exercised stale retention and removal. The first audience harness changed its input before the callback had necessarily consumed it. A separate release signal allowed deterministic checks during a pending refresh, after withheld fields with selection retained and after removal with focus restored. Refs, event file hashes and clean status matched before and after. The trusted operator must reauthorize each read. No background polling or real planning conversion.

Clean candidate and integrated Viewer 0.1.0 wheels matched SHA-256 `c3b2278718282c6a996920845f230ed55acdfaeb975657571d521ffe1ef86b6a`. Both passed the build, schema check, ESLint, TypeScript, 50 web tests (95.45% line coverage), 75 installed Viewer and preview tests with 21 subtests, and package dependency checks. The coverage gate reported 591 integration cases of 10,538 (5.61%). New automated tests use fakes or isolated DOMs. The installed browser exercise is separate. No hosting, distribution or production activation.

```text
schema 73770cd8b93cfeff636d7572f11ecc8031202c1a8f90863b6f84aa8ea6618b1b
boundary-cycle cycle
containment-conflict held
diamond matched
epic-gates matched
gate-cycle cycle
internal-cycle cycle
invalid-blockers held
missing-child held
missing-epic held
nested-boundary matched
outside-scope matched
partial-incoming matched
partial-outgoing-empty matched
partial-outgoing-known matched
restricted-intermediate matched
reverse-only matched
```

## Verification and disposition

Independent Grok 4.7 SAR and XPR accepted `cb97d8e7562507d9bbfcbe0f0505ef90739b76a8`. The initial review requested changes. The revision binds the approved epic, distinguishes withheld state, draws on insertion, follows the full admitted parent path and shares board identity. The D2 required-child hold remains in place with a separate partial external regression. The primary registration was unavailable. The private review used a scoped diff with tools disabled. [Checks](checks.json) · [CI](https://github.com/kburson/aitm/actions/runs/50722949251/attempts/1) · [Trusted verifier](verified.json) · [Push workflows](trunk-jobs.json). Integrated tree `b92668a51ce35e7ed93d638a60b36a7f5aa50577` matched the verified tree.

Manual signoff 2026-12-21T03:58:38+00:00. Partial Actual 0.513 hours rolls up the recorded intervals below, including waits. The intervals are elapsed observations, exclude unmeasured work and are unsuitable for calibration. D7 includes common qualification and review.

- #1372 · 2026-12-21T03:27:51+00:00 to 2026-12-21T03:31:16+00:00 · 0.0569 h
- #1373 · 2026-12-21T03:31:16+00:00 to 2026-12-21T03:31:37+00:00 · 0.0058 h
- #1374 · 2026-12-21T03:31:37+00:00 to 2026-12-21T03:32:39+00:00 · 0.0172 h
- #1375 · 2026-12-21T03:32:39+00:00 to 2026-12-21T03:58:38+00:00 · 0.4331 h
