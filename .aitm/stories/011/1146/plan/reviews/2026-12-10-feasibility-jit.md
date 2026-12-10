# Independent #1146 feasibility pickup review

Claude session `37db37f8-e04c-47e6-ba4b-4d225d857fbd`. Reviewed source `dd6999d5846bb04f139e8e021c378cbf46f174ff`, tree `09eadf597f93d2608f4bc5533755fece820b1042`. The delivery coordinator verified the Git objects and native admission.

# #1146 first checkpoint: feasibility JIT

**Decision: PASS for a 0.5 hr isolated feasibility JIT.** It does not authorize implementation. The experiment can run entirely outside the repo, and it doesn't touch the full acceptance bar. I read the four documents and the source files. I couldn't run git here, so I haven't confirmed that the source worktree is at `dd6999d`. The tree hash `09eadf5…` matches the baseline's, so the source is the same.

## Why it can run without lowering acceptance
- The 135 ms checkpoint is only a go/no-go gate. C52's 150 ms release-corpus gate, the full behavior suite and the real-Git fault-injection proofs all stay in force for any later candidate.
- The experiment makes no acceptance claim. Its only outputs are timing data and a recommendation to proceed or return to planning.

## Test boundaries
**Allowed**
- Work in a disposable copy of the pinned tree, made with `git archive` or `cp` into a temp dir. Don't add a `git worktree`, because that writes to the shared repo's metadata.
- Do a non-editable `uv sync --locked --no-editable --package aitm-core` in that copy, and measure the installed console entry point, not `uv run`.
- Build the fixture with `LocalWalk` (`tests/integration/test_core_walk.py:213`) and the C11 policies. Use a one-story repo in a temp dir, and run `aitm index rebuild` before measuring.
- Time fresh subprocesses with a wall clock around each one. Instrument and trace in separate runs, as the baseline did.
- A "complete" result means exit 0, `local=completed`, nonempty rows, `source=index` and the expected tree identity.

**Not allowed**
- Replaying recorded Git output, mocking Git, or relaxing snapshot checks.
- Any cache that persists between invocations, such as a daemon, a cache file or `.pyc` tricks beyond what an installed package already gets. That would break "fresh process" and the freshness semantics.
- Skipping `--refresh` or the mutable ref observations. Only immutable facts may be reused, keyed by repository, Git runtime, object ID and read boundary.
- Editing the source tree, the story files or the planning worktree.

**Open items to fix before timing starts**
- Warmup policy: the docs don't say whether the first run counts toward the "five consecutive" results. Declare it up front, preferably with no discarded runs.
- Variance: `explain` ranged 0.749–0.978 s in the baseline. Run on an otherwise idle machine and record the sample set.

## Safe failure condition
Any one of these means FAIL for the candidate:
- Any route (`show`, `list`, `explain`) lacks five consecutive complete results at or below 135 ms.
- Any payload differs from the unmodified control, including ref evidence, tree, commit or explanation.
- The 0.5 hr box expires.

On failure, keep the measurements, make no source changes, and return the candidate scope to planning. The pickup draft already says this.

## Feasibility risk
The target is a stretch. The replay-only floors were 274 ms for `show` and 398 ms for `explain`, so application time alone is about 2× the 135 ms target even with zero Git cost. Git spawns account for roughly 250 ms (`show`) and 400 ms (`explain`). Git itself used only 33 and 69 ms of that, so most of the cost is process launch. A pass therefore needs both far fewer spawns and a large cut in Pydantic and import construction (272 and 360 model classes). The baseline doesn't show that one change is enough. If the first measurement shows less than about 40% total removable cost, stop early.

## One most promising experiment
**Per-invocation memoization of immutable Git facts, with a spawn audit first.** The spawn cost is larger than the import cost (about 82 ms for the catalog), so this has the bigger lever.

1. **Minutes 0–10: classify spawns.** Wrap the Git runner in the temp copy to log argv for one `show` and one `explain` (22 and 39 starts). Mark each as mutable (live ref reads that must stay) or immutable and repeated (common-dir lookups, commit→tree, planning-tree resolution, and the second `resolve_policy` from `cli/explanation.py` that repeats `cached_refs` work).
2. **Minutes 10–25: prototype in the overlay.** Cache the immutable results for the lifetime of one process. Look at `store/objects.py` and `config.py::resolve_policy`, with a shared policy result between `cached_refs` and `preflight_policy_observation`.
3. **Minutes 25–30: measure.** Compare payload equality against the control and take five wall-clock samples per route. If this alone gets `show` and `list` near 135 ms, add the lazy `_registered_routes` bypass for fixed read routes in the same overlay.

Lazy imports cost less to try but can't carry the checkpoint alone. They are the fallback second step.
