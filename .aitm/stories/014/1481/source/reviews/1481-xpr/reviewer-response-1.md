**ACCEPT**

Exact candidate `3a38490abe98aeb313f8a4b845ed01478f75f971`, tree `fba931b88a35bf0aac38b5d4177b3717ae8f326a`, trunk base `7deb6c16ecb7cbc090683672e27a5110a298f3f1`. Blocking findings: none.

#1481. `validation.py:590-606` walks `approved[1:]` from `anchor.root_commit`, which the root check has already required to be the legacy root row. Each step still requires the history parent list and the header parents to be exactly that one predecessor, and still reports `legacy-planning-history-must-be-linear` with `first_invalid=commit`. A missing `read_history_commits`, or a `None` group, still uses `commit_header_parents`. `_walk_v1` stays on the default batch of 16. The cutover `_exact_parent` check is unchanged. `test_legacy_history_checks_batched_headers` sees one batch of `(first, tip)`, accepts a matching header through to `legacy-planning-cutover-required`, and rejects a wrong tip header.

#1482. `connection_session.py:377-390` reloads through `Workspace.require` with the session scope, identity, generation, and session, then allows the manifest only when `current.attempt == self.lease.attempt`. Empty retained capture and `manifest_applicable(...) == False` still fail the same `require`. `test_candidate_uses_synced_binding_for_same_attempt` checks the reload key, passes the reloaded binding into `manifest_applicable`, accepts `original`, and raises `Hold` for `replaced`.

The diff is those four files. It does not enable discovery, activation, or delivery. The disconnected run was not re-executed here.

Optional: a `None` batch return would lock the legacy fallback; a history longer than 16 would lock `batch_size=512`; empty `raw` and `manifest_applicable` false would lock those two refusals in the new test. None of those is a functional hole in this diff.

END-1483
