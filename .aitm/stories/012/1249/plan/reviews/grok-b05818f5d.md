# #1249 · Grok 4.7 source review of b05818f5d

Independent CLI review with grok-4.7-build. Session `01a2878a-6107-74b0-837d-27f027515e4f`. Request SHA-256 `570699823dd903c21f60f98cd9c937a7148d9334e5d530b560bb681af61831a6`.

REQUEST_CHANGES

1. `project24_reads` does not pin the seven choices to the two compared reads. Each `read()` calls `disposition(rows)` and drops the result, then the return value calls `list_project_fields(get, "kburson", 24)` again and dispositions that new snapshot. Those pairs can diverge from the retained observations and still be reported. Materialize one row tuple per read, put `disposition` of that tuple in the object `compare_reads` pins, and return choices from that pinned payload. Gate the fetch with `PROJECT` and the owner from `scope.repo` so the authorized scope and the live read cannot differ. There is no test that scope mismatches raise, or that a later field-list change fails the witness.

2. Packaged shared publication is not asserted. `run_core_walk` passes `shared=fixture_policy.name == "packaged"`, and `_integrate_and_close` only checks `walk.bare`, 14 `CHECKS`, pass codes, and `retained(...) == manifest`. Those checks still pass if `shared` is ignored or the name predicate never matches. Assert the packaged walk is shared and publishes on that path, and assert the other profile is not shared.
