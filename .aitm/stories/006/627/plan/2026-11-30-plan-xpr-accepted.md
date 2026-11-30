PASS

Plan SHA-256: `f09d75e4cf4a5ffa39c2c65711913205af69bc344437e9f5bb5b3197fd30f715`. This is the digest supplied in the packet. With zero tools I could not recompute it, so this verdict covers the revised plan text exactly as delivered.

**Material blockers:** None.

**Resolution of the prior blockers**

1. **Duration provenance and stale data: resolved.**
   - Durations now come from hosted Linux JUnit on the authenticated synthetic-merge candidate.
   - The versioned input records OS, Git and Python versions, run attempt, tested commit and tree, and a digest.
   - The 4-versus-5 lane comparison uses that same Linux inventory.
   - The chosen layout is rechecked on the final exact hosted candidate while the PR is still draft.
   - Local macOS timing is kept as a separate result.
   - Stale data is now defined: timings for IDs no longer collected are stale and cannot inject nodes. Malformed, digest-mismatched and non-integration entries are rejected, and new nodes get a conservative default.
   - Modules with module-scoped setup stay intact, C01 included, or their repeated setup is accounted for.
2. **Trace2 capture: resolved.**
   - Trace2 is captured through the event target in a disposable global config.
   - The plan verifies that adapter-originated argv contains `update-ref` with the expected-old value and `push --force-with-lease`.
   - Every start event is reconciled against an exit event.
   - In the supplied source, `Repository._run` strips only `_REPOSITORY_ENV`. That leaves `GIT_CONFIG_GLOBAL`, `HOME` and `GIT_TRACE2_*` in place, so either capture method reaches the adapter's Git calls. The required argv check guards against future drift.

**Other prior findings are addressed:**
- The ordinary case now keeps both the parent check and the check that the remote tree is still readable.
- Both parametrized remote-advance cases are explicitly retained.
- The competing-tombstone history is defined by the original and `-2` tombstone paths, the right and left identities, the exact recovery ref revision, and a fresh operation ID.
- C74 is cited as the real Git proof for idea CLI coverage, with a stub fallback.
- New mocked nodes are confirmed to classify as fast-unit.
- The lost-CAS case stays under the ref CAS row.
- Production validation is not patched, and no validator logic is duplicated.

**Non-blocking notes**
- **Define "top-level" Git launches.** Use Trace2 `sid` depth, meaning no Git parent component. Otherwise transport children spawned by `push`, such as the remote helper or pack-objects, will make launch counts noisy across Git versions.
- **Expect the final candidate to differ from the measured tree.** The tested commit/tree in the duration input will not match the final candidate, because the duration file and lane change are added afterward. The plan's final hosted recheck is the correct control. State this explicitly in the report.
- **Treat a lane-count change as a CI control change.** Moving from 5 to 4 lanes changes both `SHARDS` and the workflow matrix. The trust-policy and requalification bullets already cover this; keep them binding.

Reviewer engagement time: Unknown. Idle time: Unknown. Neither boundary was observable.

PLAN REVIEW COMPLETE