# #641 behavior-focused index build unit coverage

**Base:** c8b149af. The audit found no existing unit node directly targeting index/build.py. An import-only inspection established 37/166 executable lines and zero of 52 branch exits. No baseline test was run for this module. Acceptance is at least 150/166 lines and 47/52 branch exits. The existing C18 on-disk WAL, busy locking, and corrupt recovery witnesses remain in integration and are not invoked.

Use strict in-memory repository observations, literal documents and revision identities, function-local spies, and the Core unit isolation fixture. The SQL projection's statements are the unit under test, so exercise them with a fresh :memory: SQLite connection per case and observe rows/search state. Stub file-backed opens, process and Git boundaries. Generation pointer tests may use private tmp files and fake build outcomes. Do not create a real WAL, invoke Git, or modify production code/classifications.

| Regression to catch | Observable contract |
| --- | --- |
| Misclassify idea/draft/story ownership or process unrelated path prefixes | Choose exact owner keys across recognized and lookalike paths. |
| Restrict rebuild when no trustworthy diff exists, or preserve stale owners | Read git-diff observations without a process, verify conservative fallback and exact deletion of vanished rows. |
| Read the wrong source or misproject title, body, lifecycle and lessons | Return exact authored/story rows and sorted event evidence. Missing lifecycle leaves event evidence but no story projection. |
| Rebuild a known tree unnecessarily, accept a missing blob, or commit a partial rebuild | Inspect exact SQL rows and tree pointer before and after, verify idempotence, and verify rollback preserves the previous index. |
| Use user-controlled generation locator or delete the prior index | Accept only exact local generation basename. Reject corrupt pointer and preserve unrelated files. Failed atomic pointer replacement cleans only its temporary file. |
| Rewrite an index during a transient database lock or publish a failed generation | Busy errors propagate. Genuine corruption (including an extended error code) and not-a-database errors rebuild at an isolated generation. Pointer changes only after the replacement build succeeds and the prior generation remains intact. |

Obtain independent review before edits. Verify only the dedicated Core index build unit nodes with coverage include restricted to index/build.py, representative scratch regression controls, Ruff, exact evidence and stable HTML.
