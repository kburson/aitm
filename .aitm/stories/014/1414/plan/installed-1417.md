# #1414 · Installed evidence and controls

[PR #1417](https://github.com/kburson/aitm/pull/1417) · head 145d62b3953bc0ad83ec941f5a350b72d3ed638a · tree 1b059db3cf9587571c031a4311999f2789507284 · base trunk 19a817cc48048c13ca3826cc84cc159720dc619c. [Authenticated CI](verified-1417.json) verified the tested merge 70b9ecb273a1fe4796091cbd8a3c9b81ce40e562 against both parents and the exact tree. [Jobs](checks-1417.json). Story integration: 591/10639 (5.56%). No credit for skips.

Offline SHA-256 · GitHub 7812280b8c00b2185de39d09bbe4394a2d8bec9c4e66fcc4d532f397ac0d90e0 · Core f60a177c36c1adfdcae9340fc1037cd99b11467b694dbf37b0ff1616f5b208da · private replay 05bba99efd43045aea355e25778c6cee0a368df43633d34da34e353ab304442b.

Baseline 348 passed. Initial provisioning tests failed on the missing module. A subsequent repeat-send control reproduced duplicate draft dispatch. Admission now excludes previously sent claims and consumes each eligible effect once before transport. Ruff, formatting and the external call guard passed. 388 provider tests passed including 104 compatibility and 284 current-Core tests. Provisioning covered 141/143 statements and 34/34 branches. Provider totals 94.24% statements and 85.25% branches. 5,203 unchanged Core units passed.

Four private non-editable wheel scenarios passed through installed Core managed dispatch against simulated storage and a controlled host. Normal creation and separate losses of branch and draft replies each produced one branch and one draft. Repeat create after loss was refused. Two cold reconciliations verified the completed resource. Foreign PR identity and refused branch creation stayed pending without resend. No live mutation or full CLI claim.

## Handoff to #1176

Require operator authorization, authenticated independent creation records and host enforcement of ownership, stop and grant conditions at mutation. No live transport is supplied. Preserve the #1412 autonomous landing refusal. No production or global change.

Round 3 requested explicit mode checks, pending on a malformed send response and in-tree cold recovery. The unsupported mode and ambiguous response controls failed as predicted before correction. The conditional port must now attest the exact mode. An ambiguous ValueError from create now becomes an OSError for Core pending. The provider suite also dispatches against the simulated Core store, covering all four installed cases plus malformed response and recovery.

## Round 4 clarification · actor case

The independent port's current=lambda g: c.live and g == c.g reads c.g dynamically. The fixture changes only the current writer to 12. The mounted grant remains unchanged intentionally. Session._published calls _active and authenticated, which consults port.current(self.permit). That comparison now fails and prevents send. Changing the sent claim would test a different condition.

Reproduced with test_branch_requires_live_claim[actor] on the exact head. Private negative control changed only that lambda to return c.live, removing equality. It failed at line 979 with DID NOT RAISE (ManagedConflict, OSError). Unchanged head passed again. SHA-256 negative log 24664fa2c0dd5f367769ab42353fbc8dfea9915a42a02849a8be98af29afbe28 and positive 3be62f393f5921607a873beb897436b1f6af7bf8e959115d728ee0ecc5bd3a34. Reassess this finding against the binding and control evidence.
