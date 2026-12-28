# Preserve the native watcher witness when sibling hints arrive first

Hosted native attempt 1 failed at `tests/test_host_watch.py:67` after receiving a change hint for the root named `lost` before the expected hint for `watched`. Current trunk and candidate had the same symptom in two of ten local runs each. The native test body and watcher implementation at the failing site were identical across both revisions. The watcher delivers per-root hints with no cross-root ordering guarantee.

Amend the first `_next` predicate in `test_native_watch_reports_change_and_retires_resources` to require both `WatchKind.CHANGED` and the exact key of the root whose payload was written. The test already uses the same two-part predicate for the later healthy root. A missing or misrouted expected event must still fail. Keep the actual FSEvents/inotify runtime, source write, startup reconciliation, loss, replacement, retirement, teardown and all catalog rows.

Before accepting the revised candidate, replay the native case repeatedly, run the existing native workflow selection locally, and obtain fresh independent source review, exact hosted native and repository outcomes, and trusted verification on the revised tree. Keep the 13 newly added unit IDs and paired full unit-only coverage comparison.
