# Independent standalone spike plan review

Claude session `b22a1a97-f1ea-4d53-a579-504748ea0bd7`. The delivery coordinator incorporated the requested evidence, timing-basis, and ordering corrections after this review.

**Verdict: PASS for the planning evidence, with required corrections.** The plan makes no delivery claim, and the data supports that. I didn't edit anything. The review is based on the two files plus the story's 135 ms checkpoint wording.

**Viable work vs. passing delivery**
- The plan and `disposition` both say the timing failed. All 24 fresh samples missed 150 ms. The best were 166.5 ms for `show`, 163.4 ms for `list` and 395.5 ms for `explain`.
- Every figure in the plan's table and prose matches the JSON (medians, gaps, 75.3/116.2 ms, 181/215/44/33/3 ms).
- The plan correctly says the 59 tests do not qualify the replacement dispatcher.
- The fault cases (symbolic ref, missing index, unavailable directive) are equal to the ordinary CLI through fallback. They show the fallback works. They don't show the fast path is safe.
- No 1146 spike scripts remain. `git status` shows only the two plan files as untracked. A search for `*spike*` and `*proto*` found nothing for 1146 beyond the data JSON. I did not search outside the repo or in ignored paths, so check the disposable install and any temp directories yourself.

**Required corrections**
1. **Measure the gap against the checkpoint.** The story gate is five consecutive results at or below 135 ms. The plan measures gaps against 150 ms, and step 1 says the gap is "roughly 25–28 ms". Against 135 ms the median gaps are about 39.5 ms (`show`), 42.6 ms (`list`) and 278 ms (`explain`). Either restate them or label the 150 ms basis.
2. **Explain the drop from six Git starts to four.** The earlier six-start runs had a median `refs` stage of about 45–51 ms. The four-start runs had about 28–30 ms. The plan never says which two checks were removed. That is the main risk to real refs, the C78 seams, and the worktree and policy facts. Moved-ref tests were not rerun for the four-start variant, and the plan only says earlier ones "remain separate evidence". State which checks were dropped and why they are redundant. Otherwise treat "four starts" as unproven. Step 2 should name that as its first test.
3. **Attribute the unexplained `explain` time.** The stage medians for `explain` sum to about 344 ms against a 413 ms total, so about 69 ms is unaccounted for. `show` is only about 23 ms short. The extra ~46 ms (rendering, serialization, interpreter teardown?) isn't in the plan. Step 3 must measure it, because the plan says imports and evaluation are the only targets.
4. **Don't treat the catalogue split as an improvement.** `explain` went from 443 to 413 ms with only 8 samples per mode and 3 control samples, taken in separate runs. The plan already hedges this. Also say so in the Decision, and record the sample counts.
5. **Record the baseline and test selection.** The JSON pins baseline `dd6999d`, but HEAD is `7ac700cbd`. State whether the tree is still the same. List the 59 test IDs in the data file, since the scripts are being deleted.
6. **Make the `explain` target arithmetic explicit.** `show` is 174.5 ms, and `explain` costs about 240 ms more. Reaching 135 ms means roughly 280 ms off `explain`. The plan only argues that operation construction alone is not enough. Add the budget needed, or admit the checkpoint may be out of reach.
7. **Say the ordinary CLI is also far over the gate.** Its control medians are 510–850 ms, so "compare against the ordinary CLI" in step 4 is a parity check, not a performance bar.

**Ordering**
The ordering is sound. Step 3 is correctly the critical milestone, and the plan says a `show`/`list` improvement can't substitute for it. Step 4 keeps the 135 ms checkpoint, the C78 and index witnesses, a guard path with real Git, and the downstream gates. These are the 150 ms release-corpus gate, the 1-second transition gate, the 10-second eight-worker gate, the full suite and wheel qualification. I'd add one thing: run step 2's real-ref and fault tests before the step 1 timing counts as viable. A faster path that gives up a ref check isn't a valid result.

The conclusion holds either way: #1146 stays in Planning with no deliverable candidate.
