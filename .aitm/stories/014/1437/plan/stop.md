# #1437 · Stopped at offline preparation

December 24, 2026 UTC · Codex · attempt 1 · [accepted plan](qualification.md)

**Incomplete.** No candidate execution, source review, manual integration, child or parent delivery, terminal signoff, terminal recovery or final guard validation. Zero of 14 terminal housekeeping checks exercised. Keep #1437 Dev at 90 and #1402 Dev at 349. No adoption credit.

## Verified prefix

Fresh wheels from trunk 8a6e0056c37d2814d49f540822a2350c5bfb940b. Core SHA-256 7cb214cffb41282add32e0f3becfcd5f3380edae00ddacac5be315d0a6d684e6 and GitHub a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa. Installed package files matched 291 and 21 wheel entries respectively. Network denied for build and installed workflow. File-only Git transport for the simulation.

One new store, 40 linear planning commits through bbf4d7021aaefa65faf704448bbd1971974e8d17. Synthetic issue 1 and plan-entry issue 2 recovered from lost replies. Two POSTs, two issues. Each graduated once and followed Design, Refine, Ready for Plan, Plan and Dev exactly once. Signed Project readback cleared Backlog before promotion. Child membership, Backlog assignment and receipt each occurred once despite interruption. Missing, inactive, incomplete, stale, forged and foreign proof held. Verified original child publication 5c0ac362cc69eb64f3bbcd6299e63e325af33a4d again after parent Dev at e50715bd4982345893a389366cfb40d6534dae49. Parent Dev 04:14:48 UTC. Child Dev 04:23:42 UTC. Both document pairs used signed synthetic review inputs. Accepted child JIT against plan 3fbf2130dc212b3d975d0c25fb7fe2272b76e2d5f602ca740d8c9a4f2f89e0f2 and baseline a30e09cf0f90051133248af719adeef1c172e943. Managed pickup read the synthetic draft three times with active writer generation 2. Dev projection and replay verified.

Harness corrections retained in private logs. Used the real environment path after a prefix assertion, bound the implementation after the CLI rejected the inactive planner, and exposed installed uv on the isolated PATH. No lifecycle edits or seeded transitions.

## Reproduction and decision

At synthetic child head af6f64ebe622655056884f91f43d537754fdc3b7 run installed test prepare for issue 2, session writer, generation 2 with its current binding. uv 0.10.6 available. The synthetic profile retains [trunk preparation denial](https://github.com/kburson/aitm/blob/8a6e0056c37d2814d49f540822a2350c5bfb940b/aitm.user.toml#L33). No environment or installer receipt in the installation. Two fresh processes returned unavailable, publication not applicable, operations 9f9fed4990554677883eed63a2f6bfdc and 9936279809da4280901b7fa3c170325c. Retry preserved both tips, short Git status, three file hashes and effect counts. Even a dependency-free lock cannot reach uv sync. [Provisioning](https://github.com/kburson/aitm/blob/8a6e0056c37d2814d49f540822a2350c5bfb940b/packages/aitm-core/src/aitm_core/verification/provision.py#L375-L419) requires the exact cache before staging and only captures a new installer cache during non-offline preparation. The wheel build cache does not supply this receipt.

For a separate synthetic run, the smallest fixture change is [the #1420 preparation setting](../../1420/plan/landed-1424.md) from the start, allowing preparation in the fixture while the OS denies network. That would not prove cold startup under trunk denial. To retain denial, qualify a supported exact cache bootstrap before pickup or enable a first locked offline sync on cache miss with fail-closed behavior for unavailable dependencies and verified installer cache retention on successful offline preparation. No change applied. Preserve this run for diagnosis.

No real GitHub issuer, Project observer, draft authority, hosted checks, merge, branch enforcement, terminal coordinator or live activation verified. Project eligibility was enforced by the offline harness using installed readback. No automated PR mutations.

## Reproduction details and review corrections

Archive tree 6e6d83d25114846a60287215dbf9fd8b69a1efc9. Python 3.13.9. Core 0.1.0, GitHub 0.2.0. Requirements SHA-256 ade7013d20c147b33aa70439a162bc8deabbf4b53bbcf9ee6d967434a22d0956. Resolved host tool ~/.local/bin/uv SHA-256 240a5881367c38cbdfac25cad5d8cff2459a730339225e9373028d4453bebe05. Installed dependencies follow.

```
annotated-doc==0.0.7
annotated-types==0.8.0
coverage==7.18.0
iniconfig==2.3.1
markdown-it-py==4.3.0
mdurl==0.1.2
packaging==26.4
pluggy==1.7.0
pydantic==2.14.4
pydantic-core==2.50.5
pygments==2.21.0
pytest==9.2.0
rfc8785==0.1.4
rich==15.0.0
ruamel-yaml==0.18.17
ruamel-yaml-clib==0.2.15
shellingham==1.5.4
typer==0.29.3
typing-extensions==4.16.0
typing-inspection==0.4.5
```

The installed state_directory resolved to the fixture repository's .git/aitm. Its verification directory contained an environment lock, no environment receipts and no installer directory. The first invocation 248b88b934154350b2340061a7733871 lacked uv (child.log). The two final invocations above map respectively to resume-child.log and refusal.log. Last retry 04:26:03 UTC, 31m13s from 03:54:50. No execution followed.

The synthetic document peer uses a separate fixture key, DER SHA-256 cd7f8608919e105bf22ea4c5034c73ce9f865ecd81eb3021a537cd37401a194c. The executor signs the private manifest with the key pinned in the accepted plan. The supplemental audit pins the peer key and verifies the separate Project signatures. Parent item I1 has four durable effects in board.db including one Backlog assignment, with one signed receipt for afd24899a91f4529b72994afe7a5fafe. Child I2 has seven in ack-board.db, four for Backlog and three for Dev, with one signed Backlog receipt for dc7ee4ccb50e4ef2bdd09384f3112bf5. Parent Dev was checked in planning. No parent Dev Project projection is claimed.

[Partial Actual and Agent Cost](../retro/cost.md) includes review durations separately. Through first stop review, 0.1938 observed executor hours, 0.2347 additive hours including reviewers and 0.6037 conservative hours charging the entire session interval plus reviewer durations. See the linked table for the updated cutoff.
