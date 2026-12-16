## 2026-12-16 · #1202 implementation retrospective and signoff

**Agent** Codex worker `metrics1202`, implementation owner for #1202.
**Attempt** Final candidate after review corrections and the #1201 interoperability check, delivered through [PR #1218](https://github.com/kburson/aitm/pull/1218).
**Verdict** PASS with high confidence for opt-in capture and controlled recovery. Live qualification remains open.

I verified that local `origin/trunk` at `038a875c433607beea835d96415065338cade132` has first parent `436d24b9654fdb31e9bde24e63720e7949013f7a` and second parent equal to reviewed head `e9e80e53b168c1484b46eb5bb2957d57eab115e0`. Both candidate and merge have tree `7cf409e83191b9469aed7f4cecb76456ff9aca12`. The merge commit records 17:12:01 UTC. The saved check rollup for the candidate shows 30 successes and five skips. I read Claude's independent static PASS. That reviewer did not run the tests.

### Design, implementation and delivery

The optional Usage adapter keeps the existing session watcher and v1 delivery recorder unchanged. It applies their consent, selection, dispatch and recovery gates through separate v2 callbacks. It binds the pinned roster and authorized pickup before work, persists notification intent before forwarding, and checks independently observed receipts and terminal heads. Verified revisions preserve the original pickup. Distinct child starts and handoffs remain visible. Host observations require no fictitious worker identity.

The final locked run passed 35 isolated metrics cases and 102 adjacent tests, with six warnings. The three new modules covered 417 of 417 statements and 148 of 148 branches. Ruff lint and formatting passed. I used Core to encode and decode the nine-packet host fixture separately to preserve package isolation. Usage accepted it without gaps. The #1201 worker independently reported 6 ms verified delivery with unknown effort. The earlier full Usage run had two monitor cases that passed on isolated retry and two macOS watcher failures also reproduced on the unchanged baseline. I did not rerun the entire local suite on the final candidate.

### Misses, lessons and remaining limits

I initially scoped pickup too narrowly to one revision, allowed a second acknowledgment for the same intent, and used worker-stamped fixtures that masked the optional host identity fields. Review prompted three-revision replay tests, true producer forks, in-window clock reversal, revoked authority, and an unassigned host trace. Future checks should start with real producer wire bytes and compare consumers before review.

The installation must supply independent authority, globally namespaced event and occurrence IDs, a dedicated private database and terminal-only checkpoints. Quarantine retains a reason without the conflicting payload or per-event digest. Malformed plans or rosters can raise validation errors. Session selection still depends on private store helpers. #1207 needs a deterministic completion operation across retries and endpoint lookup after an uncertain send. A different operation can forward again. Check stale switch boundaries, post-ack activity and producers with no events during integration. This signoff covers neither live observer availability nor production receipt authority, board activation or epic qualification.

### Partial timing

Observed UTC work windows on 2026-12-16 were 16:07:34–16:15:10, 16:36:17–16:40:20 and 16:52:49–16:54:18. These include overlapping tool waits. I observed no owner wait within those windows. The intervening gaps and time to merge are unclassified for this worker. Signoff verification began at 17:12:13. These observations cannot establish continuous engagement, exact agent-hours or an independent delivery acknowledgment.
