# #1437 · Continuous installed delivery

**Passed in the #1420 offline fixture.** On December 24, 2026 UTC, installed Core and GitHub completed child delivery and parent aggregate signoff in one new synthetic history. [Exact ledger and ordered checks](ledger.json) · [Amendment and JIT](fixture.md) · [First attempt](stop.md)

## What changed

The first attempt stopped before execution because the cold installation lacked an installer receipt under preparation denial. This run used a new store, issuer services, keys and fresh wheel builds. It used no prior events, receipts or installed product imports. The fixture set test.prepare_network to allow before initialization. The real policy stayed unchanged. The outer run script invoked startup under macOS sandbox-exec with deny network* for environment creation, offline dependency installation, both builds, wheel installation, pip check and freeze. Separate sandbox wrappers applied the same denial throughout installed operations. The outer script and its build log are bound by the supplemental manifest. The initial review packet omitted the wrapper. The recorded launch script is evidence of invocation, not an OS attestation. A local bind failed with EPERM in the interpreter and subprocess. The host provided uv 0.10.6 and the fixture used a locked dependency-free checker. Both environment and installer receipts were created. This does not establish cold startup under trunk denial or provisioning arbitrary dependencies.

Trunk 8a6e0056c37d2814d49f540822a2350c5bfb940b, archive tree 6e6d83d25114846a60287215dbf9fd8b69a1efc9. Python 3.13.9, offline uv builds. All 747 regular files from a fresh archive of those package and configuration paths matched the build inputs. The dependency pin and a second offline freeze matched the recorded files. All 291 Core and 21 GitHub nonmetadata package entries matched installed bytes. The checkout supplied current test helpers. Each command used the installed product in an isolated interpreter.

| Input | SHA-256 |
|---|---|
| Core 0.1.0 wheel | 7cb214cffb41282add32e0f3becfcd5f3380edae00ddacac5be315d0a6d684e6 |
| GitHub 0.2.0 wheel | a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa |
| Synthetic policy | 43352e5249c6382e83054c857a4266f8564c28c7bb0972fc336061dfbea009f9 |
| Workflow | f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7 |
| Pinned requirements | ade7013d20c147b33aa70439a162bc8deabbf4b53bbcf9ee6d967434a22d0956 |
| Installed versions, including private wheel paths | 9752826daf855ed28939b668200b2da8b3406b026d487564bf1fe9e24e20d956 |
| Outer build launcher | a413c890de921e93c0996fc242792c64350cdc1f4f08a5369fb35f4c2941e18b |
| Checker | d4f7358237cb26ee5c797e357ef00a994d2df8f90d749ae3123d21f0e5920322 |

## One history

57 linear planning commits ending at 5304e95b51a161a103947ea1e9456f2754accb1c. The separate raw audit checked all revisions of both event streams for append-only history. Parent 1 had 34 events and child 2 had 50. Each graduated once and entered each of the seven subsequent states once. All times below are UTC.

| Gate | Verified result |
|---|---|
| Issuance | Two claims, two create requests and two issues after lost responses. Hidden observations held. Child replay changed no planning records. |
| Backlog | Each item had one signed receipt and one membership. The coordinator required current installed readback before exit. Missing, inactive, incomplete, stale, altered and foreign child evidence held. |
| Pickup | Parent Dev 04:47:35, child Backlog rechecked at that tip. Child Dev 04:56:23 after accepted plan, JIT, active generation 2 binding and three managed reads. The JIT covered src at the pinned base and matched the signed plan entry and parent generation. |
| Verification | The dependency-free assertion checked a captured file. The installed execution passed on de0d3d3501e401cc2b3888c9ea0bb2f15eacf3c5. Pending synthetic CI held promotion. A signed external fixture review activated for the tested source. |
| Integration | The local operator verified approval and updated the file remote once, then exited before recording delivery. A separate process checked raw target, ordered parents and tree against signed inputs. Missing observation and reversed parents failed. Two valid reads produced one ordinary delivery receipt for 6dd03f13dd6f08dda8c92193d77b4fe4bfff5555. |
| Child | Missing housekeeping held. After one close and one Done effect the process exited before reply. A hidden result held. A fresh process recovered without repeating writes. Mandatory disposition passed with the delivery proof. Child Done 05:07:28. |
| Parent | Review 05:09:22. Missing child proof and stale operation both held. The current aggregate used the original child result and synthetic integration ledger without a separate parent PR. The published aggregate event records aggregate-required-scope-current. Parent Done 05:12:30. |
| Current readback | Both close receipts match signed acknowledgements and all 14 ordered results per story. Each action completed once. Replaying both acknowledgements left no pending action. The parent audit refused drift and passed on current observations. The child's records remained unchanged throughout parent closeout. |

The parent Project simulator recorded membership, two revision steps, Backlog and Done. Dev and Review for the parent were checked in planning only. The child recorded the same five effects plus two three-step projections for Dev and Review. Each terminal service recorded one issue close and one board completion. Parent and child used separate item stores under the same synthetic project. The interruption and hidden terminal result were exercised on the child. Parent replay covered acknowledgement and readback.

## Harness findings

A quoting error was corrected before store creation. The initial stale-proof assertion expected an unchanged tip. The Git diff showed only an intent and its operation, with no terminal effect or lifecycle change. Both records were preserved. After parent signoff, a leaf-specific trace found no call. The [epic path](https://github.com/kburson/aitm/blob/8a6e0056c37d2814d49f540822a2350c5bfb940b/packages/aitm-core/src/aitm_core/signoff.py#L1345-L1360) records the aggregate decision directly. The parent guard was not independently observed at runtime. The workflow lists it under Done onEnter. Core persisted the epic decision in the edge slot with mode enforce and ok true. The missing and stale controls tested housekeeping. The empty trace interrupted the harness after CLI success, before the final command assertions. No signoff was repeated.

The separate readback matched the aggregate guard, signoff event, completed operation and signed effect to the same ID. Two parent terminal rows covered one close and one Done. The CLI logged verified publication, while the stored operation itself reports publication not applicable. The signed acknowledgement from seal.py ack, bare remote origin and manifest hash establish publication independently of that field. The reader also distinguishes source intent from transaction ID in each graduation. No product edits or manually seeded lifecycle transitions.

## Remaining production work

All 14 comparisons per story used synthetic observations that already matched the desired values. No proposals were produced. The update checks verified agreement without exercising field repairs or writes to Actual, Cost or Disposition. The aggregate ledger and linked-PR evidence refer to child fixture PR 100. There was no separate parent PR. The same executor controlled all fixture signing keys.

The [launcher](https://github.com/kburson/aitm/blob/8a6e0056c37d2814d49f540822a2350c5bfb940b/packages/aitm-core/src/aitm_core/cli/app.py#L250-L266) received scoped issuers and a read-only Project reader from the harness. The [provider bridge](https://github.com/kburson/aitm/blob/8a6e0056c37d2814d49f540822a2350c5bfb940b/packages/aitm-github/src/aitm_github/adoption.py#L1-L35) used synthetic authenticated sessions. Production still needs trusted issuance and receipt storage, enforcement of the Backlog exit check, fresh draft and branch observations, authenticated CI and independent reviewer identity, manual merge authorization and observation, and durable terminal coordination with current Project and issue readback. No real credentials, hosted effects, concurrency guarantees, branch protection, actual provider costs, live activation or adoption were qualified. Fixture signatures demonstrate internal consistency only. Automated PR mutations stayed disabled. #1402 retains the adoption decision.
