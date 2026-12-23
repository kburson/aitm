# #1413 · Installed evidence and controls

[PR #1416](https://github.com/kburson/aitm/pull/1416) · head f263818a684dbfe84219faf0f29e177417cdab31 · tree 0249654d7e67a53b8ff617827f9a0b3f8d39ff3c · base trunk 897c216680e0b4ea188d5a82318467a25fc1bb42. Authenticated GitHub jobs passed on 7d9b51c834146237b65fba4d417b422e70ebaba9 with both parents and the exact tree checked. [Jobs](checks-1416.json). Story integration: 591/10639 (5.56%). No credit for skips. [Verifier hold](hold-1416.json) awaiting reviewed tree disposition.

Offline SHA-256 · GitHub be8da9110728fe9c74ee6a628a832d341ffd300c494a74f5d353f12c62568805 · Core f60a177c36c1adfdcae9340fc1037cd99b11467b694dbf37b0ff1616f5b208da · private replay 081d39deedb072752127cf5cc0401ab4aa98096afdbacff8c7556d203747b340.

The initial baseline required installing local provider metadata and cached coverage in the worktree. All 307 baseline tests then passed. New coordinator tests initially failed on missing module, then seven additional attestation cases failed before explicit live pins were added. Ruff and formatting passed. 348 provider tests passed, including 104 installed compatibility and 244 current-Core cases. The new module covered 126/126 statements and 18/18 branches. Provider total 93.98% statements and 84.39% branches. 5,203 Core units passed at unchanged totals of 86.90% statements and 78.81% branches.

An external pytest harness checked installed provider and Core imports from the private non-editable wheels. It ran the real Core ordered authority against its simulated store. A controlled host independently read the published marker. Normal completion and response loss each produced a single effect followed by verified cold reads. Interruption after reservation and host refusal each retained pending with zero effects across two cold reads. The ledger was reopened for each read and mutation authority revoked. Tests also covered duplicate reservations through concurrent connections, exact pin substitutions, revoked or expired grants, lost storage and hold rejection. No full CLI, credential isolation or GitHub mutation claim.

## Handoff to #1176

Keep autonomous landing disabled after #1412. Supply genuine current attestation, independently authorized permits and conditional host enforcement including stop, exact identity, approval and CI at effect time. Preserve operator ledger continuity. A spent permit without authoritative evidence stays pending. No public release, global switch or real-data authorization.

The first candidate failed file checks on Ledger._open. The revised candidate declares only that SQLite boundary. The local guard reported exactly one production violation under the old policy, accepted the revised production inventory and continued to flag a different opening symbol. An additional corruption test failed before converting unknown database state to OSError for Core pending. Both hold and matching repair controls passed before and after the change. The broker requires a draft with literal true.

[First attempt of the corrected commit](https://github.com/kburson/aitm/actions/runs/51228076940/attempts/1) failed the unchanged Usage test test_native_inventory_rejects_raced_membership_and_replaced_inode at initial catalog revalidation. File metadata differed. The same test passed locally. Cause unconfirmed. Requested all jobs again on the same head. No test or threshold changes.

## Final verification · 2026-12-23T02:44:50.797478+00:00

The trusted trunk verifier [passed](verified-1416.json) with [reviewed tree disposition](reviews/source-1416.md). Native admission clear. All executed checks passed. Skips uncredited.
