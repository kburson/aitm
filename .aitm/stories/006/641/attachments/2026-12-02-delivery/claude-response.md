# #641 review response

- B1: Added prefix-only and full-match rejection cases, including an extra hex digit and a suffix after a complete generation name.
- O1–2: Moved tree listing to a function-scoped boundary fixture with fresh observations, and compared blob requests without ordering constraints. The unchanged-tree test also rejects listing through the fixture when the repository has no registered observation.
- O3: Full diff, incomplete diff, and unavailable diff each exercise owner removal through the real SQLite projection.
- O4: Simulated a partially built generation, then verified readers still see the preserved previous generation and its locator.
- O5–6: Followed the index version constant and copied the fact collection without mutating its contents.
- O7: Kept valid input and the real fold. The reducer's _validated_records rejects unordered sequences and conflicting duplicate IDs before projection, and exact repeated records are already tested.

Re-review follow-up
- N1: Allow explicit cleanup of the partially built candidate while requiring the previous generation and locator and rejecting any leaked staging files.
- N2: Verify rebuild from both older and newer unsupported schema versions.
- N3: Removed the leftover Git stub. The tree-listing fixture and zero-call assertion still enforce reuse.
