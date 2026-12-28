# Per-file unit coverage acceptance for #636–#641

The coverage requirement for each selected product file is at least **90% line coverage and 90% branch coverage**, measured independently on that file. Continue the focused test work on the active file until both metrics meet the requirement. Then move to the next file.

During this work, run only the unit cases selected for the active product file. Configure coverage collection to include that one file. Preserve the exact test IDs, measured revision, platform, line and branch counts, and an HTML report with uncovered lines and branch exits. Judge acceptance from the separate line and branch counts for the file. Retain behavior-first assertions and the existing integration witnesses. Compare full-project coverage after the registered per-file stories are completed.

This requirement supersedes the earlier plans' full-package unit coverage rerun and their acceptance by any positive gain. The prior test slices remain candidates for the first round of work. For #636, the current candidate's 19 focused macOS unit cases passed and covered 266/506 lines (52.57%) and 81/184 branches (44.02%). With those denominators, the minimum requires 456 covered lines and 166 covered branches.

## Unit-test design standard from #636

1. Audit the target file's uncovered decisions. For each proposed test, name the production mistake it can detect and the result that would prove the behavior. Cover the successful path and meaningful refusal, recovery, or cleanup paths.
2. Keep the production decision real. Stub only the external input or effect with literal bytes, typed observations, fake clocks, or small recording doubles. Prefer exact results, state, and resource ownership. Check interactions when they express a contract, such as releasing an acquired handle or refusing to publish.
3. Construct immutable fixtures once at module scope. Give each test fresh mutable queues, clock state, spies, and handles. Parameterize cases that differ by one input, and bound fake loops so a regression fails promptly.
4. Use a few focused negative controls on a disposable copy. For example, remove a guard and check that the test fails at the intended assertion. Keep these controls out of the delivered source.
5. Run the active file's mapped unit tests and refresh its annotated HTML report. Verify separate line and branch counts against the per-file target. Use remaining uncovered behavior to decide the next test.

The completed focused #636 measurement reached 506/506 lines and 184/184 branch exits. The tests exercised real queueing, Linux descriptor policy, and Darwin stream lifecycle using inert boundary inputs. Negative controls caught an unapproved directory, an oversized callback batch, and a callback that woke the consumer after closure. [Focused #636 evidence](https://github.com/kburson/aitm/blob/65a6cb7701c898918143323e60ed0f2f52f5b85d/.aitm/stories/006/636/attachments/2026-12-02-delivery/focused-per-file-acceptance.json)
