**Superseded checkpoint** · [Final private qualification](live.md)

# Private capture checkpoint · 2026-12-17

**HOLD for live qualification.** No delivery was enrolled or counted. This checkpoint documents private installation, scoped real session probes and controlled acceptance tests for #1210. The [qualification procedure](qualification.md) still applies.

## Installation

Built from [trunk 0edce47af26f](https://github.com/kburson/aitm/commit/0edce47af26f6db957664cc97a36cd3062af9ca2) on Python 3.13.9. The previous Core lock and package declarations were unchanged. Installed Core, Usage, Agent Cost, GitHub, Viewer and TIA from private wheels with hash-checked dependencies. All six wheel hashes, the 28-package dependency check, command help and 392 installed Core metrics tests passed. Switched the local aitm, aitm-effort and aitm-tia entry points. Kept the previous environment for rollback. The existing Usage daemon, database, credentials and enrollment were left in place. History has a separate GitHub version constraint and stays isolated.

The operator adapter is private to this installation. It is separate from the shipped wheels and has no independent source review or production approval. No shared planning-store migration, production board metric write, deployment or release. The admission command reported no blocked work. [Native sweep readback](https://github.com/kburson/aitm/commit/aa5bc9834820a659ec1fbe9c065d6f2ef11e6612) was recorded.

| SHA-256 manifest | Digest |
|---|---|
| Wheel set | `82433e1c1be898d2aaf70de556d7d14523bb26ce7cb5e4ef707254671671761c` |
| Private observer including tests | `90c87613b412a4b2f4d66d162d52cd73e98b69f9cf27bd87e6fc87c21042b255` |

## Two bounded probes

A separate process followed only this coordinator's explicitly selected source from its enrolled byte offset. It checked file identity, persisted observed facts and kept response quantities separate. Pre-existing chat history was excluded. The watcher stopped after each probe. Activity covers bounded harness intervals from tool return to request, which may include scheduling latency. Neither probe spans a story. Never backfill these values into Actual or add them to a later interval that already includes them.

| Probe | Pickup to release, ms | Observed agent-ms | Intervals | Replayed facts | Cached input | New input | Output | Billed |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| A | 17040 | 16048 | 3 | 9 | 324425 | 3131 | 465 | Unknown |
| B | 16072 | 15164 | 2 | 7 | 258422 | 810 | 510 | Unknown |

Both replays preserved timestamps and had zero journal gap reasons. B matched each distinct response to one bounded interval through installed Usage and Agent Cost. Total tokens were 258422 + 810 + 510 = 259742. No rate or billing authority was assumed.

## Controlled checks

Twelve adapter tests and lint passed. An ordering regression found during testing showed that canonical key sorting could change the lead actor on reopen. Explicit actor order now survives restart. The board correctly held an absent estimate and basis. The four subsequent runs used a typed planning estimate, exclusive in-memory board, local viewer, fixture proof, installed Core and a separate private inbox process. Repeated reads and recovery retained the same sealed identity per run. The local consumer persisted an acknowledgment on first readback and rejected a changed payload under the same key.

| Controlled case | Matching numeric comparisons | Live verdict |
|---|---:|---|
| Usage absent | 16 | HOLD |
| Sequential with usage | 21 | HOLD |
| Two overlapping actors with usage | 22 | HOLD |
| Shared root with two children | 21 | HOLD |

No case demonstrates real independent worktree isolation, handoff or live authority. The registry reader rejects missing, altered or unsupported attestations. A verifier independent of the measured actors must authenticate the actual enrollment, completion channel, assignments, source inventory and terminal receipts. The standalone one-session probe has no permission to certify itself.

## Proposed delivery selection

Project 24 contained 671 items. Cross-checking all 13 open issues eliminated closed entries #466, #467, #1213 and #1215. Higher-ranked #258 still requires an audience and hosting decision under #1171. #257, #259 and #260 depend on hosting. #418 tracks a sweep flag and #523 depends on #1199.

[Rank 140 #264](../../../002/264/plan/dependency-maps-implementation-plan.md) has an accepted private static scope and no open blockers. Three delivery units would require separate issue identities and a pickup review. Keep D5 onward and all hosting outside this proposed split.

1. D1 pinned snapshot admission, one sequential implementer.
2. D2 conformance fixtures and projection in separate worktrees, followed by an evidenced fixture handoff and integration.
3. D3 static output and D4 static qualification as two ordered child scopes in one shared workstream. Preserve the root effort once. Leave unsupported child allocations unknown.

Before pickup, confirm the split and the receiving channel. Bind the actual run inventory, trusted verifier and ordered actor roster. Connect live delivery proof, CI and independent review evidence to the observer. Exercise genuine concurrent approval, interruption and post-merge retry across the runs. Compare independent receipts against sealed source, controlled board and private viewer. Record latency and any gaps. Require a full live suite PASS before closing #1210 and #1199. Keep #523 blocked.
