# #1248 · Grok 4.7 source review of d8d5e67e8

Independent CLI review with grok-4.7-build. Session `01a28772-f25c-7382-8abe-925862d63612`. Request SHA-256 `4f03f5beebbccd04bff5bcc0306e46b002c726bc607c56681adf826fa6a47062`.

REQUEST_CHANGES

1. `routes.start` forces guarded terminal closure for every hosted, non-open, non-reversal outcome on `kburson/aitm`, even when the port has no `finish`. `Traversal` then raises `Hold("guarded terminal closure unavailable")`. Existing closeout on this repository cannot complete unless the new session terminal is installed.

2. `Terminal.finish` cannot resume a lost acknowledgement or a partial update. If `confirmed` is still false and either `issue-closed` or `board-terminal` is already true, it raises `Hold("unexpected early closure...")` and does not re-read or call `advance`. A retry after a partial send sticks there permanently.

3. The Done projection audit is not wired to that terminal. `actions.verify` calls `backlog_factory()` / `current()`, which returns the bound session or the disposable host. The session defined here has no `housekeeping_audit` or `published_manifest`. Any failure, including `ValueError("unconfirmed terminal audit")`, is rethrown as `OSError`. With `aitm.user.toml` committed, `core.backlog.project` cannot record a confirmed readback.

4. `Terminal.finish` calls `host.advance` whenever the operation is unconfirmed, and the new test asserts that send. There is no rehearsal or cutover switch. This child requires live cutover to stay disabled, and the housekeeping doc says these files do not authorize a writer.

5. Qualified dispose ports in `cli/lifecycle.py` are installed only when `existing is None` and the route is abandon, supersede, duplicate, or an unverified promote. A story that already has an attempt never takes that branch, so real disposal stays on the unqualified ports.
