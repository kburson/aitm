# Per-file unit coverage acceptance for #636–#641

The coverage requirement for each selected product file is at least **90% line coverage and 90% branch coverage**, measured independently on that file. Continue the focused test work on the active file until both metrics meet the requirement. Then move to the next file.

During this work, run only the unit cases selected for the active product file. Configure coverage collection to include that one file. Preserve the exact test IDs, measured revision, platform, line and branch counts, and an HTML report with uncovered lines and branch exits. Judge acceptance from the separate line and branch counts for the file. Retain behavior-first assertions and the existing integration witnesses. Compare full-project coverage after the registered per-file stories are completed.

This requirement supersedes the earlier plans' full-package unit coverage rerun and their acceptance by any positive gain. The prior test slices remain candidates for the first round of work. For #636, the current candidate's 19 focused macOS unit cases passed and covered 266/506 lines (52.57%) and 81/184 branches (44.02%). With those denominators, the minimum requires 456 covered lines and 166 covered branches.
