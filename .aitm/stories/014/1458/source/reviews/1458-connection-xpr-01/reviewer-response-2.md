**ACCEPT**

Base `472dea82899fd2ee66372bb458ecd3c8c243555a`, head `7788f9402a4cf5c6b8e71b6e8ef1efab581f02b8`, tree `e06cfb0d7ace0e9d117e55441d51fabd1c132c5e`.

Findings: none.

The packet matches the accepted design for this local connection. The owner-signed schedule and permit bundle are lookup-only, the journal inserts a full preimage once before any mutation, and `exchange` drops the invocation-local reference before the recheck. Unclaimed, replayed, revoked, and bot sends do not leave the machine. Writer reads stay on `GET repos/{repository}` and the exact schema query; other reads go through the pinned reader. Issue creation uses the approval-stable marker, keeps Core’s operation id and claim token off that body, and records a separate binding that recovery must match. Field initialization sends only for an absent value under `W` and fresh suppression, with a stable per-issue key, receipt check for a claimed equal value, and no overwrite. The mounted session still refuses a missing session, and Core keeps publication, adoption checks, and the terminal decision. The legacy pinned Core job ignores the three new test modules; the candidate Core job runs them.

Later qualification gates in the accepted design remain in force.

END-1466