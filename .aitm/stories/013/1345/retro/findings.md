# #1345 · Core suppressed duplicate issuance

**Duplicate creation was refuted on the tested Core path.** The direct issuer control created a duplicate. Calling that adapter alone bypasses the persisted claim and gives a misleading prediction for the actual path.

## Reproduction

Use the c20 shared repository fixture and a GitHub pilot issuer with synthetic credentials and a counting in-memory inventory. Reserve the same plan entry once. Call IdentityAuthority.dispatch_or_observe with fresh clients over the shared tree for the initial call and two restarts. Hide the accepted issue for the first restart, then reveal it. Count provider creates and inspect the shared claim and issue records.

| Case | Creates | First restart | Second restart |
| --- | ---: | --- | --- |
| Normal | 1 | Original ID | Original ID |
| Crash after claim before create | 0 | Uncertain | Uncertain |
| Accepted create, lost reply | 1 | Uncertain | Original ID |
| Interrupted after observation before retention | 1 | Uncertain | Original ID |
| Foreign marker on first restart | 1 | Uncertain | Original ID |
| Authentication absent throughout | 0 | Uncertain | Uncertain |
| Direct issuer, accepted send with lost reply | 2 | Second create | Duplicate refused |

All six Core cases retained generation 1 only. Four retained one issued identity. Neither the pre-send interruption nor the unauthenticated case retained an issue. The direct control had no Core claim. The existing two-worker lost-reply and fenced-absence tests also passed.

## Decision

Keep Core as the sole dispatch route. The prior review identified a real limitation of the adapter but did not establish a second send through Core. Core requires proof of absence and a stopped sender to advance a claim. Stale inventory supplies neither. No evidence here justifies another dispatch ledger. A crash before the send can leave a safe but unresolved claim. Do not infer absence or retry permission from an empty inventory.

[Execution record](../../1346/retro/execution.md)
