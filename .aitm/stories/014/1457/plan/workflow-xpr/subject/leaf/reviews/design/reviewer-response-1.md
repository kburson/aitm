**ACCEPT** `4138fdcb7c23a609ab26cfc342dd26474a773dded654a59ac17c8df7521786a5`

Findings: none.

Story 900002 matches the accepted 900001 child. Title, scope, and all six acceptance checks are present. `--details` is valid only with `--check` and exactly one issue. Additions and removals are reported separately, each with ascending prerequisite numbers, including an explicit empty marker on either or both sides. Default output stays byte-for-byte. Sync behavior and existing exit behavior stay as they are. Invalid `--details` use exits unsuccessfully before comparison output, sync, or any write. Every preview does zero planning, board, or relationship writes. Comparison, repair, and sync logic stay intact, and the report stays on the read-only check boundary.

Verification is isolated board-sync tests with fake issue reads and spies on every planning, board, and relationship write, covering add, remove, mixed, no change, default output, and invalid combinations.

This accepts the design document only. It does not treat the rehearsal input as implemented or delivered.