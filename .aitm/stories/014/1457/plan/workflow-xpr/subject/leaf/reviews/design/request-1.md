Formal direct XPR #1457 design round 1. Grok 4.7 High independent reviewer. Codex author and responder. No tools, no delegation. Decide ACCEPT or REVISE naming exact SHA256 4138fdcb7c23a609ab26cfc342dd26474a773dded654a59ac17c8df7521786a5. List actionable findings with IDs or none. Under 300 words.
Owner selected Blocked-By preview for disconnected rehearsal only. This is the simulated sole child 900002 under 900001. Review its design against the accepted parent plan below. No feature spending, product work, or live operations. Review the exact design as an input to the simulated lifecycle. Do not require delivery at document stage. The rehearsal tests the installed order and stops on any real refusal. No credit for simulated inputs as completed work.
TARGET START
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
TARGET END
---
{"schema":"aitm.doc/v1","role":"plan","story":900001,"title":"Review Blocked-By changes for one issue","source":"source:8620726aa297177c963ebdc5da6d9f9e75466b2d:912c695cff46be025030f2709c26340e53cd5d58","decomposition":{"first":{"kind":"story","description":{"title":"Preview exact blocker additions and removals","scope":"Read-only opt-in details for one issue. No change to default output or writes.","actor":"Operator","want":"see exactly which prerequisites would change","so_that":"I can verify a sync before applying it"},"agent_hours":3.5,"size":"S","priority":"P1","deliverable":"Opt-in single-issue check output and tests","verification":"Isolated board-sync tests with fake issue reads and spies on every planning, board and relationship write covering add, remove, mixed, no change, default output and invalid combinations","acceptance_criteria":["Show additions and removals separately with ascending prerequisite numbers in each group","Show an explicit empty marker on either or both sides","Preserve byte-for-byte default output","Preserve sync behavior and existing exit behavior","Require --details with --check and exactly one issue. Invalid use must exit unsuccessfully before comparison output, sync or any write","Zero planning, board or relationship writes for every preview"],"dependencies":[]}}}
---
One required entry. Use isolated failing tests with fake issue reads and spies on every planning, board and relationship write. Cover add, remove, mixed, no change, default output and invalid combinations. In tools/board_sync/local_sync.py accept --details only with --check and one issue. Render that issue's computed adding and removing sets as sorted prerequisite numbers, including an explicit empty group. Return at the existing check boundary. Do not change comparison, repair, sync, or normal output. Run the focused board sync tests and retain zero-write and default-output evidence. Complete the parent only after this child passes and its delivery is verified. No other feature work. Rehearsal only, no authority to implement the feature.

Assert ascending prerequisite numbers, explicit empty markers on either or both sides, byte-for-byte default output, unchanged sync and existing exit behavior. Invalid --details use must exit unsuccessfully before any comparison output, sync or write. Require all of these checks for acceptance.
