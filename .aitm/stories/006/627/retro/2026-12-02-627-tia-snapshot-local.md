# TIA snapshot and advisory probe local evidence

All 50 existing workflow cases retain native-form object bytes and the production parser, exact hosted binding and parent order, raw modes and paths, physical worktree capture, and refusal conditions. They still assert observed filesystem mode and bytes, disjoint index/HEAD/worktree data, mutable input drift, ambiguous merge bases, shallow history, intent-to-add and unmerged stages, and exact rename paths. A separate integration test protects the native Git subprocess and pipe behavior using a tiny physical loose-object repository with no Git setup or teardown.

On the same macOS machine and checkout with coverage off, predecessor 835d447fecf333b8c65b940508e7cd703d34a353 took 32.96 pytest seconds and recorded 1,696 direct plus 24 descendant Git starts across 50 cases. All were attributed. Replacement 72cb9fbb1440020061101ab3a5ab55052702ae23 took 0.15 seconds in each of three samples, with zero Git starts and zero Python-audited process attempts. OS denial caught the predecessor and all 50 after cases passed with denial. No case exceeded five seconds. Collection and setup/call/teardown durations are attached. The observer does not inspect stdin or launches that suppress both trace contexts. An independent process audit guard covers the replacement fixture paths.

The separate adapter integration crossed eight direct Git calls and no descendants on supported macOS. It used Apple's Git because Homebrew Git 2.42.1 lacked the mandatory offline option. One real profile query was recorded on the older Linux Git before the adapter skipped. Offline Linux independently passed 49 workflow cases, with the same filesystem-normalization assertion skipped as intended when aliases are absent. No workflow launched Git there. The targeted coverage scope moved from 1,096 to 1,073 of 2,116 lines and from 280 to 270 of 832 branches. The 23 lines and 10 arcs all belong to native pipe handling, which the separate installed adapter integration exercises.

#627 remains Dev and #628 draft pending full-suite qualification.

- [Matched timings and observer results](../attachments/2026-12-02-627-tia-snapshot-local/tia-snapshot-local-evidence.json)
- [Genuine TIA endpoint observation](../attachments/2026-12-02-627-tia-snapshot-local/native-adapter-macos/summary.json)
- [Offline Linux status and toolchain](../attachments/2026-12-02-627-tia-snapshot-local/native-adapter-linux.log)
