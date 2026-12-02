# TIA selection workflow local evidence

All 53 existing cases continue to run real TIA Git object validation, raw diff parsing, local filesystem checks, inventory reconciliation and selection. Seeded native Git-format responses preserve staged R100, invalid UTF-8 path bytes in a committed tree, and the ordered two-parent tested commit with genuine divergence and mismatched path sets. The test also exercises rejection of an unsupported Git profile and discovery of a usable profile via stubbed process responses. Product files and category inventories are unchanged.

On the same macOS worktree and interpreter with coverage off, predecessor 9e2f7b5948c40c73ecc72db059becba4c5afb583 passed in 65.46 pytest seconds with 3,333 direct and 70 descendant Git starts. Python audit recorded all 3,333 direct starts. All starts were attributed to a test node. Replacement f2b8f5917c2a38b9f989fadfa9b133223b53ae0c passed in 1.95, 1.96 and 1.96 seconds, with zero direct or descendant Git starts and zero Python-audited process attempts. OS Git-exec denial caught the predecessor and all 53 replacement cases passed under denial. No case exceeded five seconds.

Fresh coverage of the same TIA scope fell from 1,807 to 1,784 of 2,116 executable lines and from 581 to 571 of 832 branches. The 23 lines and 10 arcs are exclusively in the native Git pipe process runner. The existing real-Git snapshot cases still cross that runner at this candidate. Collection and setup/call/teardown durations are attached. Trace2 does not inspect stdin, and a process that drops both trace contexts would be outside this observer. The replacement also uses an audit guard and an independent OS denial run.

#627 remains Dev and #628 remains draft pending whole-suite qualification.

- [Local results and collection timing](../attachments/2026-12-02-627-tia-selection-local/tia-selection-local-evidence.json)
- [Node setup, call and teardown](../attachments/2026-12-02-627-tia-selection-local/tia-selection-node-timings.csv)
