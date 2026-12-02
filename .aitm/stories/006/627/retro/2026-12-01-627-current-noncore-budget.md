# Current Usage, repository tooling, and macOS native Git budget readback

Coverage-off measurements ran without an execution deadline on macOS arm64 from exact head 3e8c4acc85266043467a5add3f94d54d49219c27 at base a506d168498595d62bb7cc8ca36ad869e87065cd. Linux-only cases have separate hosted coverage. Core timing is separate.

| Scope | Outcomes | Wall time | Direct Git | Git descendants |
| --- | --- | ---: | ---: | ---: |
| Usage product | 1,779 passed, 1 Linux-only skip | 140.54 s | 1,969 | 332 |
| Repository CI, board, and dashboard tooling | 851 passed, 84 subtests passed | 295.96 s | 11,400 | 210 |
| Native macOS Usage and host cases | 39 passed | 1.47 s | 0 | 0 |

Usage launches came from five modules. Core export had 875 starts, pinned report publication 720, session publication 566, pinned report reads 79, and pinned inputs 61. The three read-side modules account for 1,015 starts. Repository tooling had 16 modules with starts. The largest were TIA selection (3,403), working-tree reporting (2,500), snapshot (1,217), local execution (961), and controls (861). Every observed start was attributed to a case. The catalog of over-five-second cases is sorted in each scope's summary.

An initial Usage preflight found that the observer mutated a shared environment mapping used by the launcher golden-byte test. Restricting the observer's context-restoration edits to Git process environments fixed that preflight failure. The corrected full Usage run passed with the same Git totals. The repository run allowed only offline signature verification with its fixture bundle and custom trust root. Tests ran under a credential-free home with outbound network blocked apart from localhost. Git Trace2 and Python audit are separate observers. Git batch stdin and native children that bypass both observers remain measurement gaps.

These scopes alone observed 13,911 Git starts. The full-suite ceiling remains open. The readback does not advance #627 or change #628's draft status.

- [Usage outcomes, module totals and slow cases](../attachments/2026-12-01-627-current-noncore-budget/usage-summary.json), [phases](../attachments/2026-12-01-627-current-noncore-budget/usage-phase-timings.csv.gz) and [argv](../attachments/2026-12-01-627-current-noncore-budget/usage-git-argv.jsonl.gz)
- [Repository tooling outcomes, module totals and slow cases](../attachments/2026-12-01-627-current-noncore-budget/repository-summary.json), [phases](../attachments/2026-12-01-627-current-noncore-budget/repository-phase-timings.csv.gz) and [argv](../attachments/2026-12-01-627-current-noncore-budget/repository-git-argv.jsonl.gz)
- [macOS native outcomes and slow cases](../attachments/2026-12-01-627-current-noncore-budget/native-summary.json) and [phases](../attachments/2026-12-01-627-current-noncore-budget/native-phase-timings.csv.gz)
