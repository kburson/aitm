FAIL

Plan SHA-256: `cfa791e36ee4e09aa1a3bf348bee1b3e191e94282d1196ad647acd8519373736`. This is the digest supplied in the packet. With zero tools I could not recompute it, so the review binds to the text as delivered.

**Material blockers**

1. **The source of shard durations is unspecified.** The current `MODULE_SECONDS` values come from hosted Linux pilots (46418129653, 46418783307). The plan's only stated full measurement run is local macOS with no time limit. It then says "rebalance Core CI using measured integration node durations" and "verify the final assignment from the final full run" without saying which platform those durations come from.
   - macOS wall times are not a defensible stand-in for hosted Linux lane loads unless the plan says so and justifies it.
   - Required fix: the versioned duration input must record its provenance (platform, Git/Python, run or commit identity).
   - Required fix: the 4-versus-5 lane choice and the per-lane loads must be confirmed from hosted lane JUnit/pytest evidence on the exact candidate before readiness. Local loads alone are only predictions.
   - Required fix: "stale metadata" needs a definition, e.g. entries for uncollected nodes, or a provenance digest that no longer matches.

2. **Trace2 launch counts may silently miss AITM's own Git calls.** The plan tests "ambient Git variable isolation" in the adapter. If that isolation strips `GIT_TRACE2*`, an environment-variable Trace2 capture would count only the test helper's `git` calls and the installed CLI's calls, not the adapter's.
   - That would break the acceptance item for exact launch counts and the before/after comparison.
   - Required fix: state a capture method that survives isolation, such as `trace2.eventTarget` in the disposable `HOME`/global config.
   - Required fix: add an explicit check that the baseline contains adapter-originated launches, for example `update-ref` and `push --force-with-lease` events.

**Non-blocking findings (no change required to pass)**

- **Core request:** The plan meets it. Real Git is kept for atomic discard, the C05/C19 compare-and-swap paths, C09/C64 leased push, durable replay with an unchanged operation ID, and the retained recovery ref. Disposable remotes only, and no real GitHub issue or PR creation.
- **Fixture plan:** It avoids duplicating validators.
  - The competing-tombstone fixture is conditional on the validator accepting the same observable history.
  - It falls back to the production competing discard.
  - Patching production validation is forbidden.
  - The criterion "same externally observable history" should name what is compared: the `-2` suffix allocation, the right/left identities, the recovery ref revision, and the fresh operation ID.
- **Ordinary-case assertion list:** It omits two assertions the test makes today:
  - the prior draft tree object is reachable on the remote (`cat-file -t … == tree`);
  - the discard commit's parent is the pre-discard revision.

  Keep both explicitly.
- **Race cases:** "Keep applicable real remote-parent and no-tombstone outcomes" should say that both parametrized race cases (disjoint and attachment) are retained unless an equivalent real-Git proof is named. Otherwise "applicable" allows dropping one.
- **Idea CLI coverage:** If `idea add` and `idea list` leave C19, name the existing real-Git create-publication proof, not just "unit evidence".
- **Node-level packing:** Splitting a module across lanes repeats module-scoped fixture setup. The measured per-node durations, with setup attributed to the first node in each module, will then understate loads. Either group by module where module-scoped fixtures exist, or measure setup separately.
- **New unit tests:** Confirm they classify as `fast-unit` under `floor.core_categories`, so the unit-only lane and the 92% floor gates count them.

**Recovery (one governed revision authorized):** Amend the timing-and-rebalance and measurement bullets to cover blockers 1 and 2. Then resubmit the exact revised plan with its new SHA-256.

Reviewer engagement time: Unknown. Idle time: Unknown. Neither boundary was observable.

PLAN REVIEW COMPLETE