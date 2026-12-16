## 2026-12-16 · #1206 implementation retrospective and signoff

**Agent** Codex worker `metrics1206`, implementation owner for #1206.
**Attempt** Second implementation pass after the initial hosted qualification failure, delivered through [PR #1222](https://github.com/kburson/aitm/pull/1222).
**Verdict** PASS with high confidence for provider normalization, pricing and compatibility within the accepted scope.

I verified that merge `ea38ac97c852d55b192f2d24fa0d00e0a1542971` has first parent `f0ef06ed3959de557d4f419bfdea2dd3849c7682` and second parent equal to reviewed head `f982b377c05c82e235ae6ee797f8ce0b15737cef`. The delivered and reviewed trees both equal `b4d51f6f516f53448fdd4ccdaf3ac9847b540878`, with an empty diff. I checked the saved Claude Sonnet 5.5 independent source review PASS and the hosted rollup of 30 successes and five skips for that head. The merge commit records 20:03:10 UTC.

### Outcome and evidence

The implementation follows design section D and plan #1206. Usage preserves one pseudonymous request binding and its watermark. Agent Cost checks the expected inventory, deduplicates exact replay, detects conflicting identities and keeps measured quantities, reported amounts, estimates and attributable bills separate. A corrected card produces a new pricing digest. Missing evidence stays visible through unknown or partial results. Ten new tokens at USD 2 per million produce a USD 0.000020 estimate with no inferred bill.

Provider conventions below refer to the delivered local source. Adapter paths are relative to `packages/aitm-usage/src/aitm_usage/effort/adapters/`.

- Codex `codex.py:88–131` includes reads in gross input and reasoning in output. Gross 100 less 40 reads yields 60 new. Nonzero creation is unsupported and absent writes remain unknown.
- Claude `claude.py:134–163,182–201` folds reads into adapter input and retains separate five-minute and one-hour creation buckets. With 50 plain, 40 reads, seven short writes, three long writes and 20 output including five thinking tokens, the result is 60 new and 20 output. The fixture rates yield USD 0.000256.
- Grok `grok.py:84–163,293–329` and `packages/aitm-usage/src/aitm_usage/monitor_types.py:92–121` establish that retained gross includes reads and creation and output includes reasoning. Gross 100 with 40 reads and 10 writes yields 60 new, including those writes. The fixture estimate is USD 0.000250. Seven reported ticks equal USD 0.0000000007 per `packages/aitm-usage/README.md:15`. Agent Cost separately enforces the exact trillionth-unit boundary from `packages/aitm-agent-cost/src/aitm_agent_cost/cost.py:79–85`.

The final focused run passed 47 tests with 294 of 299 statements covered across both new modules and branch coverage above 92%. Ruff checks and formatting passed. Running the unchanged legacy Core and dependency pins through the corrected qualification script on the reviewed head passed 29 installed Agent Cost, 17 producer, 16 Core receiver and 26 candidate v2 tests.

### Misses and lessons

My first installed check used current Core, overlooking that hosted Agent Cost installs the older pinned Core. Its collection failed on the missing metrics package. I reproduced this with the original wheel hashes, added an explicit unsupported-version check and required a second interpreter using candidate Core with installed Usage and Agent Cost. Future work should run both combinations before handoff. A privacy test also caught a numeric field leaking through a TokenCounts subclass. Only the exact adapter type is now accepted.

The broader local Usage run had two failures and two setup errors. Three passed on rerun. The native filesystem watcher timed out waiting for its first event on both the branch and unchanged base. I left watcher behavior untouched. My signoff covers sanitized fixtures and package compatibility. The trusted host must still authenticate the inventory, assignments and billing evidence. Core owns allocation. This work establishes no live bill, board publication or epic qualification.

### Partial timing

All times are UTC on 2026-12-16. My observed implementation windows were 18:00:17–18:06:47 and 19:42:11–19:43:32, including local tool waits. Signoff verification began at 20:03:32. Independent review ran 19:58:38–20:02:43. The intervals do not establish continuous engagement, exact agent-hours or recipient acknowledgment. I observed no owner wait during my implementation windows.
