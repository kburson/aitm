# Epic #484 aggregate metrics

Installed lifecycle guards and recovery closed on December 8, 2026. This report covers the epic’s direct coordination and all six completed children. Times shown in the milestone table are Central Standard Time (UTC−06:00). The planning evidence is pinned to [be1ca3bc2](https://github.com/kburson/aitm/commit/be1ca3bc2efce08210a5c127f62a918f6a16962d). [Epic #484](https://github.com/kburson/aitm/issues/484) · [Aggregate PR #624](https://github.com/kburson/aitm/pull/624)

## Cost and token usage

| Issue and source | Codex cached input | Codex new input | Codex output | Grok cached input | Grok new input | Grok output | Verified Grok calls | Billed cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| #79 [record](../../../000/79/retro/2026-11-30-79-agent-cost.md) | 21,881,728 | 160,369 | 47,016 | 3,200 | 91,828 | 36,268 | 1 | Unknown |
| #80 [record](../../../000/80/retro/2026-12-08-80-agent-cost.md) | 27,287,168 | 335,863 | 61,728 | 9,344 | 501,657 | 125,103 | 4 | Unknown |
| #81 [record](../../../000/81/retro/2026-12-08-81-agent-cost.md) | Unknown | Unknown | Unknown | 2,048 | 74,577 | 36,937 | 1 | Unknown |
| #82 [record](../../../000/82/retro/2026-12-08-82-agent-cost.md) | Unknown | Unknown | Unknown | 2,048 | 94,546 | 33,223 | 1 | Unknown |
| #506 [record](../../../005/506/retro/2026-11-30-506-agent-cost.md) | 27,367,168 | 100,396 | 40,217 | 2,048 | 94,788 | 30,927 | 1 | Unknown |
| #507 [record](../../../005/507/retro/2026-11-30-507-agent-cost.md) | 35,585,664 | 106,353 | 43,986 | 2,048 | 83,488 | 31,038 | 1 | Unknown |
| #484 [direct](2026-12-08-484-agent-cost.md) | Unknown | Unknown | Unknown | 3,200 | 172,155 | 29,707 | 1 | Unknown |
| **Six children · recorded subtotal** | 112,121,728 | 702,981 | 192,947 | 20,736 | 940,884 | 293,496 | 9 | Unknown |
| **Epic and children · recorded subtotal** | 112,121,728 | 702,981 | 192,947 | 23,936 | 1,113,039 | 323,203 | 10 | Unknown |

Combined recorded usage is **112,145,664 cached input**, **1,816,020 new input**, and **516,150 output tokens**. The Codex sums use partial story-scoped records for #79, #80, #506, and #507. The December #80 record carries forward its November coordinator usage and two reviews once, and adds two later reviews. All ten completed Grok calls, including failed reviews, reconcile to individual provider receipts. The stopped #624 reviewer invocation has unknown usage. A verified dollar total is unavailable. [Earlier #80 record](../../../000/80/retro/2026-11-30-80-agent-cost.md) · [Stopped #624 invocation](../plan/2026-12-08-pr-624-review-transport.json)

## Effort, observed idle, and review runtime

| Issue | Timing receipts | Agent turns | Idle events | Gap markers | Recorded agent effort | Observed idle | Review runtime |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| #79 | [Receipt 1](../../../000/79/attachments/timing/c76-native-engagement-1-79.json) · [Receipt 2](../../../000/79/attachments/timing/c76-native-engagement-2-79.json) | 121 | 87 | 3 | 1m 24.732s | 17m 7.127s | 10m 49.000s |
| #80 | [Receipt 1](../../../000/80/attachments/timing/c79-native-engagement-1-80.json) · [Receipt 2](../../../000/80/attachments/timing/c79-native-engagement-2-80.json) · [Receipt 3](../../../000/80/attachments/timing/c79-native-engagement-recovery-80.json) | 156 | 113 | 5 | 2m 15.139s | 31m 49.086s | 23m 56.000s |
| #81 | None registered | — | — | — | Unknown | Unknown | 5m 2.000s |
| #82 | None registered | — | — | — | Unknown | Unknown | 4m 54.000s |
| #506 | [Receipt 1](../../../005/506/attachments/timing/c102-native-engagement-1-506.json) · [Receipt 2](../../../005/506/attachments/timing/c102-native-engagement-2-506.json) | 82 | 42 | 3 | 3m 4.516s | 14m 21.117s | 9m 22.000s |
| #507 | [Receipt 1](../../../005/507/attachments/timing/c103-native-engagement-1-507.json) · [Receipt 2](../../../005/507/attachments/timing/c103-native-engagement-2-507.json) | 93 | 56 | 3 | 4m 49.592s | 11m 50.708s | 7m 28.000s |
| #484 direct only | [Receipt 1](../attachments/timing/ep484-native-engagement-1-484.json) | 9 | 22 | 1 | 6.869s | 42.462s | 4m 5.000s |
| **Six children · measured subtotal** | Partial coverage | 452 | 298 | 14 | 11m 33.979s | 1h 15m 8.038s | 1h 1m 31s |
| **Epic and children · measured subtotal** | Partial coverage | 461 | 320 | 15 | 11m 40.848s | 1h 15m 50.500s | 1h 5m 36s |

Recorded effort uses the planning timing projector, which removes overlap within an actor’s work and excludes recorded idle. Observed idle is the union of bounded idle intervals across the selected issues, so overlapping tool waits count once. Review runtime sums elapsed time from verified reviewer invocation to return. It can overlap recorded tool idle and may include provider latency. The receipts do not establish total effort, total idle, or owner wait. #81 and #82 have no registered effort or idle intervals, and #80’s refreshed delivery and the epic’s final integration lack complete timing coverage. The long interval during the #80 review hold and recovery is included in calendar elapsed. The records cannot classify that entire interval as idle.

## Delivery elapsed and milestones

**Delivery elapsed from Planning admission to closure was 7d 16h 8m 22s.** From epic issue creation to closure, elapsed was **11d 2h 1m 22s**. The delivery clock runs once across overlapping child work. Its original **21.5 agent-hour** estimate already covers the six children.

| Issue and journal | Planning checkpoint | First Dev | Review entries | Closed | Planning to close |
| --- | --- | --- | --- | --- | ---: |
| [#79](../../../000/79/events.jsonl) | Nov 30 08:44:46 | Nov 30 08:45:20 | Nov 30 08:56:34 | Nov 30 09:11:57 | 27m 10s |
| [#80](../../../000/80/events.jsonl) | Nov 30 10:18:38 | Nov 30 10:19:06 | Nov 30 10:33:31<br>Nov 30 10:51:42<br>Dec 07 23:56:42 | Dec 08 00:02:19 | 7d 13h 43m 40s |
| [#81](../../../000/81/events.jsonl) | Dec 08 00:26:47 | Dec 08 00:27:15 | Dec 08 00:31:10 | Dec 08 00:37:00 | 10m 13s |
| [#82](../../../000/82/events.jsonl) | Dec 08 00:19:46 | Dec 08 00:11:59 | Dec 08 00:20:29 | Dec 08 00:26:15 | 6m 29s |
| [#506](../../../005/506/events.jsonl) | Nov 30 09:13:37 | Nov 30 09:14:23 | Nov 30 09:30:11 | Nov 30 09:43:12 | 29m 34s |
| [#507](../../../005/507/events.jsonl) | Nov 30 09:46:04 | Nov 30 09:47:09 | Nov 30 10:04:34 | Nov 30 10:14:31 | 28m 26s |
| [#484](../events.jsonl) | Nov 30 08:41:50 | Nov 30 08:43:27 | Dec 08 00:41:00 | Dec 08 00:50:13 | 7d 16h 8m 22s |

#82’s Planning checkpoint is the retained pickup publication. Its Dev timestamp is the source PR creation, which preceded that publication by 7m 47s. Its elapsed row uses the recorded publication as the start. The #80 review entries come from the planning journal. The additional review on the earlier base appears in the source receipts and is included in review runtime. The aggregate merged at 00:46:55 CST, passed exact trunk push CI, and closed at 00:50:13 CST. [Aggregate trunk verification](../plan/2026-12-08-pr-624-trunk-landing.md)
