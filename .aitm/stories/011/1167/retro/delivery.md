# #1167 delivery and sign-off

Codex signed off December 13, 2026. Delivered with high confidence for the [bounded journal fix](../plan/2026-12-13-design-plan.md). [PR #1168](https://github.com/kburson/aitm/pull/1168) merged into trunk at 14:52:53 UTC as 1cd252acaace6263338be261bdeccf97d999923b. Both [reviewed head and synthetic merge](../plan/test.json) match the landed tree cbe26e49ebb00885066c53f9d8efaf3617bdb60d. No deferred Usage or NTFS selector changed.

The shared sidecar check revalidates only a zero-link rollback journal whose type, owner and mode pass. A missing name follows existing behavior. Other second observations receive strict validation with no further retries. A repeated zero link still holds. The original 16 failing regression cases now pass. All 38 focused tests and 4,338 guarded units passed. The [private installed trials](../plan/verification.json) exercised 10 real rechecks with zero holds across 8,000 trials. All 500 cross-process rounds and interrupted-write recovery passed. The natural race was observed only on macOS. Scripted metadata cases cover both platforms.

[Independent source PASS](../plan/reviews/source.md) · [CI jobs](../plan/checks.json) · [Trusted verification](../plan/trusted.json) · [Post-merge CI](https://github.com/kburson/aitm/actions/runs/49124159468)

The first [base job](../plan/attempt1.json) failed test_native_inventory_rejects_raced_membership_and_replaced_inode in unchanged Usage code. The candidate passed and a full rerun passed on both sides. No retry or threshold was added to that test. Future race investigations should retain the rejected metadata at the first observation.

The offline build from landed trunk matched both [hosted wheel reports](../plan/hosted-wheel.json) and the local stress build byte for byte. The #72 installation stays pinned to the earlier build. Its qualification does not extend to this candidate. No distribution was published.

## Agent Cost

| Agent | Cached input | New input | Output | Verified billed USD |
| --- | ---: | ---: | ---: | ---: |
| Codex through 2026-12-13T14:57:17.132Z | 5,792,640 | 22,479 | 11,131 | Unknown |
| Claude plan | 27,554 | 34,647 | 2,877 | Unknown |
| Claude regrade | 9,192 | 34,458 | 857 | Unknown |
| Claude source | 100,421 | 40,353 | 2,244 | Unknown |

Snapshot since the prior turn, before final housekeeping. Claude new input includes cache creation. Active timing is incomplete. Actual remains unset.
