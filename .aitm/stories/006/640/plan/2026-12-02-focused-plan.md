# #640 behavior-focused capture unit coverage

**Base:** c8b149af. Frozen direct C33 unit test passes and covers 46/223 lines and 2/80 branch exits. Target at least 201/223 lines and 72/80 branch exits. Existing real worktree and C33 filesystem witnesses keep their classifications. Under the Core unit audit hook use strict fake repository observations and function-local state, a real typed manifest, and private pytest paths or descriptor doubles. No real Git, worktree, subprocess, or network. No production edits or coverage exclusions.

| Failure mode | Observable outcome |
| --- | --- |
| Use a stale/non-story binding, mismatched or fenced policy, wrong current branch, dirty tracked files or wrong lineage | Public capture admission holds before exporting; exact fake binding and referenced tree are accepted. |
| Accept a tracked symlink, bad mode, missing pinned bytes or case-insensitive extra declaration | Refuse exact mismatched paths. Valid input records independently expected SHA-256 and executable bits; extra matching observes the pinned/case-sensitive inventory. |
| Follow an unqualified extra file or overlook replacement during read | Contained read refuses symlinks, nonregular input and changed open/entry metadata, and closes descriptors. |
| Export inside a registered worktree or allow an output to overlap a tracked/declared input | Refuse before creating an export. Disjoint roots, related paths and boundary separators have distinct cases. |
| Retain partial export after membership/bytes/source drift | Cleanup leaves no export or manifest. Stable export contains exact bytes, modes, sorted entries and canonical manifest. |
| Accept tampered/unsealed/aliased export or stale manifest coordinates | Verify that changed bytes, permissions, inventory, hardlinks, aliases and pinned tree changes return false. Test applicability without requiring an export for retained manifest checks. |

Get independent plan review. Implement source/tracked/extra inputs, export readback/applicability, and capture orchestration in separate Core unit modules. Freeze baseline and run only selected capture unit cases with coverage recorded only for capture.py. Validate with focused mutation scenarios, Ruff, browser HTML and exact node evidence.
