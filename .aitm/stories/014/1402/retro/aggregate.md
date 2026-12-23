# #1402 · Aggregate validation and engagement correction

Codex · 2026-12-23T18:39:29Z · Signed partial assessment. The three offline children are Done. Real adoption is unverified. Keep #1402 in Dev and #1260 blocked.

## Delivery evidence

| Story | Scope | Evidence |
|---|---|---|
| #1420 | Installed leaf and repairs | [PR #1423](https://github.com/kburson/aitm/pull/1423) and [PR #1424](https://github.com/kburson/aitm/pull/1424) merged to trunk. [Signoff](../../1420/retro/close.md) |
| #1421 | Interrupted close recovery on a7a36e665 | [Results](../../1421/plan/results.md) and [signoff](../../1421/retro/close.md). Assessment only. No delivery PR. |
| #1422 | Parent qualification on a7a36e665 | [Results](../../1422/plan/results.md) and [signoff](../../1422/retro/close.md). Assessment only. No delivery PR. |
| #1402 | Planning protection | [PR #1426](https://github.com/kburson/aitm/pull/1426) merged to c85b47b69. Four subsequent local commits through 02284e930 covering issuance and membership remain offline. |

## Actual engagement and Agent Cost

This dated reconstruction supplements the original signoffs. Each child spans first Refine through planning Done on 2026-12-23 UTC. Direct epic work consists of the other portions of the 29 completed executor turns from 04:52:06 to 18:32:50. The late audit itself is excluded. A shared turn is split at the recorded boundaries. The parent receipt excludes child intervals.

Partial engagement uses timestamped Codex turns, including short tool calls. It excludes gaps between turns, context compaction, identifiable polling and waiting calls and conservatively all tool round trips longer than five seconds. This omits some active tool work. Excluded time includes waits and unclassified gaps. It is not a measured owner wait. No independent reviewer time is imputed. Use only as partial observed effort, unsuitable for calibration.

| Story | Window UTC | Clock ms | Engaged ms | Excluded ms | Actual h |
|---|---|---:|---:|---:|---:|
| #1420 | 05:12:09–13:25:36 | 29607000 | 5384524 | 24222476 | 1.4957 |
| #1421 | 13:30:32–14:09:07 | 2315000 | 1029510 | 1285490 | 0.2860 |
| #1422 | 14:09:12–14:22:32 | 800000 | 579739 | 220261 | 0.1610 |
| #1402 | Direct turns | 9466065 | 6579230 | 2886835 | 1.8276 |

Child subtotal 6,993,773 ms. Direct epic plus children 13,573,003 ms (3.7703 h). The direct clock column sums only the direct portions of turns. Reviewer costs remain separately itemized on the signed records. Billed USD unknown. Codex counts use individual response usage records once per response, assigned by recording timestamp. Split turns can include context shared across stories. New input excludes cached reads. No token-to-dollar extrapolation.

| Story | Turn and start UTC | Engaged ms | Cached input tokens | New input tokens | Output tokens | Billed USD |
|---|---|---:|---:|---:|---:|---:|
| #1420 | 2 04:57:19 | 97768 | 1876723 | 6912 | 3653 | Unknown |
| #1420 | 3 05:17:40 | 156948 | 2802694 | 14630 | 5787 | Unknown |
| #1420 | 4 05:23:35 | 1202899 | 21843577 | 157475 | 43713 | Unknown |
| #1420 | 5 06:02:46 | 306729 | 4337598 | 40126 | 10191 | Unknown |
| #1420 | 6 06:20:36 | 3325826 | 72731127 | 433928 | 117143 | Unknown |
| #1420 | 7 13:19:51 | 294354 | 3224820 | 96559 | 8763 | Unknown |
| #1420 | Subtotal  | 5384524 | 106816539 | 749630 | 189250 | Unknown |
| #1421 | 8 13:28:55 | 782935 | 16940504 | 82459 | 26843 | Unknown |
| #1421 | 9 13:54:40 | 67079 | 1951017 | 12524 | 2265 | Unknown |
| #1421 | 10 14:05:35 | 179496 | 3693047 | 13573 | 6890 | Unknown |
| #1421 | Subtotal  | 1029510 | 22584568 | 108556 | 35998 | Unknown |
| #1422 | 10 14:05:35 | 579739 | 6384302 | 94718 | 21249 | Unknown |
| #1422 | Subtotal  | 579739 | 6384302 | 94718 | 21249 | Unknown |
| #1402 | 1 04:52:06 | 172336 | 846242 | 38154 | 5372 | Unknown |
| #1402 | 2 04:57:19 | 700951 | 8653589 | 92519 | 24530 | Unknown |
| #1402 | 7 13:19:51 | 27938 | 544072 | 3640 | 1622 | Unknown |
| #1402 | 8 13:28:55 | 94918 | 1681142 | 19149 | 3022 | Unknown |
| #1402 | 10 14:05:35 | 22218 | 288034 | 1017 | 556 | Unknown |
| #1402 | 11 14:26:43 | 270698 | 2823159 | 32515 | 8906 | Unknown |
| #1402 | 12 14:33:39 | 210012 | 3037091 | 32779 | 7069 | Unknown |
| #1402 | 13 14:39:46 | 53163 | 650666 | 4081 | 1588 | Unknown |
| #1402 | 14 14:47:09 | 51201 | 665714 | 3550 | 1822 | Unknown |
| #1402 | 15 14:49:02 | 258292 | 5031932 | 36832 | 8348 | Unknown |
| #1402 | 16 14:54:47 | 152404 | 3176154 | 13833 | 5272 | Unknown |
| #1402 | 17 15:26:56 | 423231 | 6056544 | 66533 | 16983 | Unknown |
| #1402 | 18 15:36:21 | 493468 | 5177407 | 43765 | 13620 | Unknown |
| #1402 | 19 16:01:36 | 179104 | 2210127 | 27258 | 5463 | Unknown |
| #1402 | 20 16:05:17 | 360813 | 6795628 | 56005 | 12590 | Unknown |
| #1402 | 21 16:12:42 | 438350 | 8798486 | 40453 | 16131 | Unknown |
| #1402 | 22 16:20:53 | 369503 | 7859985 | 31620 | 13561 | Unknown |
| #1402 | 23 16:27:59 | 469151 | 5213226 | 72944 | 17567 | Unknown |
| #1402 | 24 17:33:35 | 445152 | 7358021 | 58960 | 15380 | Unknown |
| #1402 | 25 17:49:32 | 25506 | 554922 | 2879 | 902 | Unknown |
| #1402 | 26 17:51:46 | 374125 | 6969098 | 40477 | 14383 | Unknown |
| #1402 | 27 17:58:52 | 364790 | 11103812 | 37455 | 12456 | Unknown |
| #1402 | 28 18:16:08 | 354489 | 6217078 | 68404 | 15579 | Unknown |
| #1402 | 29 18:25:08 | 267417 | 3232056 | 29896 | 8218 | Unknown |
| #1402 | Subtotal  | 6579230 | 104944185 | 854718 | 230940 | Unknown |

## Aggregate acceptance

All nine private evidence inventories passed SHA-256 verification. All six available manifest signatures verified. The same offline child received a Project acknowledgement before leaving Backlog. Manual delivery, Review and terminal publication each recovered under the tested interruptions. A separate replay after a crash between writes held on partial closure. The simulated operator completed only Done. Independent readback verified one close, one Done, one signoff and one completed projection. Recovery was operator-assisted. The earlier interrupted harness trial is retained separately. The parent qualification used its own fixture. No hosted first cycle or real parent and leaf adoption is credited.

| Offline package | Inventory SHA-256 |
|---|---|
| between-1402 | 6ff0f2698c7b1af504a5f3297fe38d0241a0639d8f99dd0bbca783b6c92f7830 |
| continuous-1402 | bed416a2a0d4f7a67d259d5ab85d93d0360b562051d014786d3a10ceac42623b |
| entry-1402 | 095394193dc011d3fde440a6f1124ed17a894dd6610367fb102ecf894df8b565 |
| entry-ack-1402 | bacb52ad19e649296011b49f0f5ed23eb15c3721e0e5f6ed8690a8dc598c10fe |
| issuance-1402 | 09cc774db708c0018f9747632761dab9ae7388bc1fdcc1b02cbccc96bf07beff |
| items-1402 | 8acfa40414e9380803bcf0a97f06e4f01200579cf6467e8c3477d882144282f5 |
| pickup-1402 | b965066a7b5bdd3a5587b3ad98abbfe1cbfb9cfa3019f0f58c5b20cfb40f3f04 |
| status-1402 | 21a0e9180d0fe023da2934cc5cf6fcbdd4ee682bd6907b6ba3c6be9298633320 |
| terminal-child-1402 | 90642c2d97f973d389d952bcdf4400d061a6b5b1c57d8c2a922b40eb540fa95d |

At planning 6f4914c71, installed inventory counted 813 headers, 9,647 records, 9,644 mapped events, 1,446 dependencies and 750 parent links. All 52 issuance holds (#470–#521) have distinct plan keys and share source publication 0945941c6. All lack an explicit source path. The historical ledger hash matches the [reconciliation receipt](../../../000/2/plan/2026-11-26-core-native-reconciliation-receipt.json). The mapper still rejects those aliases. Preserve the reservations and resolve their exact sources before migration. No legacy events were rewritten.

The selected launcher still points at build 0edce47af26f. No active store was present in the trunk checkout. The [approved design](../design/adoption.md) requires a resource-specific private pilot, independently tested restore, migration and separately authorized real freeze and cutover. Current evidence cannot sign off those gates. Keep automated PR mutations disabled. No approval to proceed into #1260.
