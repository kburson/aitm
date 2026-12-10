# #1145 Durable event recording, acknowledgement, and replay

**Supported in the controlled fixture.** Durable intake before acknowledgement made publication recoverable from retained bytes after a process exit, an unavailable publisher, and an expected-head conflict. A terminal cursor read from a separate producer record exposed a missing final event even though the remaining export was a valid hash-chain prefix. Direct publication also recovered when the sender retried with the original bytes. If the sender could disappear before it retried, direct publication alone left a detectable but unrecoverable gap.

## Inputs and method

- Accepted spike and parent plan at planning commit `80858a344e338e83de66a35fdf884bc62a31bde5`. Trunk reference `e7fd060643959d3f86a1784ee579731e20e9ddfd`.
- Draft PR #1142 at `afe8814501269dde991a65eee8fc32cbcaf6ebaf`. The experiment calls the unmodified `check_capture` from `tools/story_dashboard/capture_audit.py`. The adjacent file is a byte-exact copy, SHA-256 `7cd11aa16030fab7ca2e433041adf40e8dfac81e3d8b7b5752618cea80dca1dd`. The PR's receipt validation also checks occurrence timestamps and window bounds. This run exercises the capture validator directly.
- A separate, short-lived producer process wrote one boundary tuple `(1, 4)` and per-event digests to a producer SQLite database, committed, and exited. The tuple came from the fixture's original source stream. It was never computed from planning or outbox rows. The fixture retained no event payload in that producer witness. The four synthetic events were pickup, user block, user unblock for the same request, and terminal boundary. The experiment then wrote canonical event bytes to an outbox SQLite database and/or a publication SQLite database. SQLite used rollback journaling and `synchronous=FULL`. A persisted integer served as the publication head.
- Subprocesses exited abruptly at the declared write fault with `os._exit(71)` or `os._exit(72)`. The next operation opened the database independently. No stdout acknowledgement escaped either injected exit. Every case used a separate temporary fixture, and the database files were removed when the run ended.

## Fault matrix

| Fault | Exact observation and disposition |
| --- | --- |
| Direct crash before commit | Exit 71, zero publication rows, head 0. Sender retry committed one row. |
| Direct crash after commit before acknowledgement | Exit 72, one committed row, head 1. The same event retried against head 0 returned `already-committed`, with one row and head 1. Different bytes for the same identity returned `conflicting-bytes`. |
| Direct publisher unavailable | The final call returned `unavailable`. Publication retained cursors `[1,2,3]`, the outbox had zero rows, and the reader returned `capture-fault: missing capture events`. The sender's later retry of the original final event restored Complete. |
| Interrupted user unblock | Exit 71 before the unblock intake transaction committed left outbox cursors `[1,2]`. The exact retry committed then exited 72 before the acknowledgement, leaving `[1,2,3]`. The second retry acknowledged the original. Changing its request identity returned `conflicting-bytes` with the original still retained. |
| Publisher unavailable and competing head | Intake acknowledged the fourth event while the publisher returned `unavailable`. Publication had zero rows and intake had four. An unrelated head advance from 0 to 1 caused `stale-head`, with zero publication rows and all four intake rows preserved. |
| Publisher crash and replay | After reopening at head 1, the publisher committed the first event and exited 72. Readback found one published event and four outbox rows. Replay returned `already-committed, committed, committed, committed`. Readback returned the original four events, and the validator paired `event-2->event-3`. Repeating replay returned four `already-committed` results without moving head 5 or adding rows. The capture validator accepted an identical duplicate and rejected a divergent duplicate. |
| Missing middle event | Producer cursor bounds remained `[1,4]`, and publication had `[1,2,4]`. The reader reported `capture-fault: missing capture events`. Empty replay preserved the fault. Replaying the exact original third event restored Complete. |
| Missing final event | Producer cursor bounds remained `[1,4]`, and publication had `[1,2,3]`. The three hashes matched the full chain's prefix, and the independent cursor still caused `capture-fault: missing capture events`. Deriving the terminal cursor from the export lost that continuity diagnosis. The draft validator independently rejected that prefix for its missing terminal kind. Empty replay preserved the fault, and replay of the exact fourth event restored Complete. |
| Structurally complete but changed payload | A contiguous export with a changed terminal timestamp passed structural capture checks but failed the producer digest check. A contiguous export with the wrong unblock request failed with `unblock has no recorded user block`. |

## Acknowledgement and recovery contract

1. Use a source-owned stream scope and stable event ID. The first acceptance must bind the assigned cursor to the exact canonical bytes. A producer awaiting acknowledgement needs to be able to retry the same observation after restart or prove that its transition and the capture write are atomic. A failed transaction before the first durable write cannot recover its own payload.
2. Commit the append-only local event and its source position before returning a capture acknowledgement. Use the existing producer journal as the durable outbox if it can supply exact replay. The fixture split the authoritative witness, retryable events, and publication to make the fault observable. The smallest implementation can store the source cursor and replayable events in the same local journal, provided that export generation never defines or advances that cursor.
3. Publish using the expected planning head. After an uncertain outcome, read the exact committed receipt bytes and journal registration from planning. A complete byte-equivalent pair is already published. A changed head with no equivalent publication permits a validated retry against the fresh head. Conflicting bytes or a partial pair require reconciliation and a capture fault. Advance a publication checkpoint, if used, only after exact readback.
4. Seal the source terminal cursor at the authoritative workflow boundary. Verify the enrolled stream identity, cursor bounds, continuity, event and request identities, scope, payload integrity, and matching boundaries using separately read source evidence and a pinned planning export. Missing or unverifiable source evidence keeps Complete unavailable. Replay only when the original bytes are recoverable, and retain the fault while an enrolled stream remains incomplete. A missing user unblock keeps the affected interval unresolved.

## Reproduce and qualify

Run from this artifact directory with standard-library Python. `result.txt` contains all 26 asserted observations. Tested with Python 3.14.6 and SQLite 3.53.4 on Darwin arm64.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 experiment.py > reproduced.txt
cmp result.txt reproduced.txt
```

This qualifies subprocess-crash recovery for the disposable SQLite fixture. It uses a local stand-in for an unavailable publisher and a competing planning head, synthetic producer seals and request events, and fixture digests over canonical JSON. Machine power loss, durability across host replacement or persistent-volume failure, remote Git planning transactions and retry semantics, actor authorization for terminal seals, and live user-unblock capture remain for the controlled prospective pilot. The experiment manually reintroduced the original bytes for lost-event recovery. A genuine event omitted before it reached an enrolled authoritative producer is outside what its cursor can detect. The pilot must independently demonstrate authoritative event emission, including the actual user unblock, that a real recorder restart preserves replayable storage, that planning readback verifies the exact receipt and registration, and that an independent producer cursor survives an export loss.
