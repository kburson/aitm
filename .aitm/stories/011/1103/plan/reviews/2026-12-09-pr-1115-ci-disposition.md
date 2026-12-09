# PR #1115 hosted CI retry

The first authenticated CI attempt for exact head `74a7d0b11662299844dce7d7c59ea6cefa0a1120` failed in the Usage inventory test `test_native_inventory_rejects_raced_membership_and_replaced_inode`. Its precondition inventory observed a metadata change before the test's deliberate race. The evidence collector then failed because the Python job had no complete success evidence. Core CI completed successfully on the same head. [First CI attempt](https://github.com/kburson/aitm/actions/runs/48400382800/attempts/1) · [Core CI](https://github.com/kburson/aitm/actions/runs/48400382958)

Git verified identical Usage, workflow and CI-tool paths between the exact integration base and the candidate. The named test independently passed on the exact integration base in 1.36 seconds on Darwin. CI was rerun against the same immutable head. The final trusted verification must use the authenticated successful attempt and its own exact artifact.
