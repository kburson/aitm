# Usage pinned reads and Core export local qualification

Nine legacy cases passed in 16.83 seconds on the same macOS arm64 host with 944 direct and 71 descendant Git starts. Three coverage-off replacements passed in 0.84, 0.90 and 0.86 seconds. They recorded zero Git starts and exactly five Python CLI subprocess launches per sample, the same Python count as the legacy run. The included per-node data records setup, calls, teardown, elapsed and counts. No case exceeded five seconds. Git-exec denial stopped the old Git fixture and passed all nine replacements. Git batch stdin and launches outside both process observers remain measurement gaps.

The real Usage readers enforce pinned commit, path, and mode rules using seeded immutable bytes. The recursive listing test exercises the real bounded pipe reader and verifies the live simulated child receives cleanup after the two-byte read crosses the one-byte test limit. Export cases retain the independent v1 SQLite receiver with exact output, reconciliation, retry, and pricing behavior. Fresh-process CLI cases retain the real installed entrypoint, stdout, key error handling, report JSON/text and export bytes.

The three deterministic boundary cases moved to fast unit, four real SQLite receiver cases became local integration, and the two CLI process cases remain systems integration. Local macOS collected 1,645 unit and 135 integration, with the same 1,780 total. All 1,645 local unit tests and all 48 tests in the three focused modules passed. Same-scope Usage unit-only coverage rose from 17,378 to 17,400 of 20,685 lines and from 5,061 to 5,067 of 7,100 branches.

Exact legacy head d56303460a43cd9a6e81ae086342e3e241d6855c and new head 92c6384cccff7a5108d0d0e87d2d5d7b13573986 used base a506d168498595d62bb7cc8ca36ad869e87065cd. Independent exact Grok 4.7 plan review passed before edits.

- [Exact plan](../plan/2026-12-01-627-usage-read-plan.md) and [Grok 4.7 verdict](../attachments/2026-12-01-627-usage-read-local/usage-read-plan-review.json)
- [Matched runtime, counts and provenance](../attachments/2026-12-01-627-usage-read-local/usage-read-local-evidence.json), [per-node phases](../attachments/2026-12-01-627-usage-read-local/usage-read-node-timings.csv), and [legacy Git argv](../attachments/2026-12-01-627-usage-read-local/usage-read-before-git-argv.jsonl.gz)
- [Unit-only coverage before](../attachments/2026-12-01-627-usage-read-local/usage-read-unit-coverage-before.json.gz) and [after](../attachments/2026-12-01-627-usage-read-local/usage-read-unit-coverage-after.json.gz)
