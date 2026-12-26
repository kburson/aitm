---
{"schema":"aitm.doc/v1","role":"design","story":900002,"title":"Preview exact blocker additions and removals"}
---
Read-only opt-in details for one issue. No change to default output or writes.

An operator can request --details only with --check and exactly one issue. Report the existing comparison’s adding and removing sets separately at the read-only check boundary. Leave comparison, repair and sync logic intact. Disconnected rehearsal only.

- Show additions and removals separately with ascending prerequisite numbers in each group
- Show an explicit empty marker on either or both sides
- Preserve byte-for-byte default output
- Preserve sync behavior and existing exit behavior
- Require --details with --check and exactly one issue. Invalid use must exit unsuccessfully before comparison output, sync or any write
- Zero planning, board or relationship writes for every preview

Isolated board-sync tests with fake issue reads and spies on every planning, board and relationship write covering add, remove, mixed, no change, default output and invalid combinations.
