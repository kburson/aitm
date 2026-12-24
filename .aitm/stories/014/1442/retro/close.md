# #1442 · C1 delivery and sign-off

24 December 2026 UTC · Codex, implementer and closure owner · Attempt 2 accepted with high confidence.

[PR #1444](https://github.com/kburson/aitm/pull/1444) was squash merged into trunk at 2026-12-24T21:26:10Z as [4637c7bc4823aa4efb53e85f288c3e26159f8a97](https://github.com/kburson/aitm/commit/4637c7bc4823aa4efb53e85f288c3e26159f8a97). Verified the remote target, sole parent 6fb3d9018b1bfb27c32b715683b2fd0d11de1340, identical full diff and identical tree 8221e0fbdeb5316ddaaeeee4b602958cbebdcd73 with reviewed head 577adadc4c500ac7491b4a3db218b3a894173d85. Revert this one squash through review if a regression appears.

[Checks and independent verdicts](../plan/delivery-checklist.md) · [Before, after and rollback](../plan/c1-evidence.md) · [Agent Cost](cost.md)

## Delivered behavior

C1 now reads the registry directly at all three sites. Two imports stay lazy and the forwarding API remains. The cold lifecycle loaded two managed submodules instead of eight. The offline replay tested recovery only. No claim of live adoption, authority, speedup or production behavior. No release or native selector change. Native admission was clear.

Rebuilt from trunk. The Core and GitHub wheels matched the tested SHA-256 values 628890138a7141997c784486cb342ad4129e1a49026aae8b99549d7f1306154d and a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa. All eight new tests passed against the fresh Core installation. Explicit order and identity probe matched. Both modern and historical consumer installation checks passed.

Reran the #1441 inventory with only PIN updated on the reviewed and landed revisions. Identical [six path hashes and changes](../plan/delta.csv) and [reference differences](../plan/references.csv) against #1441. The 1,360 files yielded 60,924 indexed references, including textual matches and line shifts. All three production imports point to machine.slots. No user command or public interface changed.

## Scope and retrospective

- C1 delivered as approved with four owner-approved inventory entries. The first CI failure exposed a missing planning dependency. Compare collected IDs with the CI catalog before freezing future test paths. The separate hosted cap and coverage check caught this even though the base CI verifier passed.
- C2 remains deferred for separate provider approval. C3 retains distinct writer checks. C4 retains both adapters pending external consumer evidence. No quarantine or retirement. #1441 was closed. No change to #1402 qualification, #1176, #1260 or epic #1.
- The cold probes and restored-wheel failures established that the tests distinguish the two implementations. Keep the rollback rehearsal and review the registry digest when the registration contract changes.
- Estimate three hours, size M. Partial measured executor engagement 0.2969 hours through verification. Waits, prior planning and final housekeeping are excluded. No complete billed cost or training observation.

Signed by Codex after verifying delivery on 24 December 2026 UTC.

## Closure readback · 24 December 2026 UTC

The final delivery gate was verified sign-off and [publication of the evidence](https://github.com/kburson/aitm/commit/35c3e1e7ccb10a3a0a898b7deb5e6a5d3556e8a2). [Issue #1442](https://github.com/kburson/aitm/issues/1442) closed completed at 21:27:25 UTC. Project 24 and the planning Done checkpoint followed at 21:27:33 UTC. Confirmed both the issue closing reference and the Project Linked pull requests field identify only #1444. The PR references #1442 in return. Disposition Delivered was read back on the issue and Project. Rank 339, M, estimate 3, Actual 0.2969 with partial coverage. Agent Cost table and timing receipt published. Verified billing remains unknown.

Removed the local story and reversal worktrees and local story branch after retaining recovery bundles. Retained the remote PR source and private evidence. No active dependency, native request, release, or further cleanup candidate was opened by this delivery.
