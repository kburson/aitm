# Live private qualification for #1210 and #1199

**PASS** on 2026-12-17 UTC.

Build from trunk 0edce47af26f. Enrolled sources only. Independent Ed25519 verification of each case, controls and suite binding. Core exported the sealed reports. A private in-memory GitHub board adapter exercised the project fields and the local viewer projected the same reports. No production board metrics, public output or historical rewrites.

## Observed clocks

All durations below are milliseconds. Agent effort and overlap sum actor time. Engaged wall counts simultaneous work once. Acknowledgement to readback includes observer processing.

| Run | Actual | Effort | Engaged wall | Overlap | Unclassified agent time | CI | Review | Readback latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| run1228c | 1580753 | 393891 | 393891 | 0 | 1191935 | 681000 | 50801 | 21538 |
| run1229a | 2064720 | 821246 | 624888 | 196358 | 4770820 | 854000 | 242468 | 2125 |
| run1230a | 3102013 | 1254892 | 1105407 | 149485 | 5610765 | 1623000 | 377539 | 1590 |

Sum of sampled cycles 1.874302 h. Cumulative effort 0.686119 agent-hours. Active wall 0.590052 h. Overlap 0.096068 agent-hours. These cycles omit gaps between runs and earlier work. They do not measure the full epic or establish savings.

Effort sums per-actor unions of generation intervals. Engaged wall is their cross-actor union. Overlap equals effort minus engaged wall. Unclassified assignment time includes waits between calls and cannot be added to delivery time. No idle intervals were explicitly identified. CI and review may overlap engagement. Clock precision is 1 ms.

## Independent reconciliation

### run1228c · sequential · PASS

24 comparisons with zero differences. Pickup 1797523436557, inbox acknowledgement 1797525017310 UTC Unix ms. Actual = (1797525017310 − 1797523436557 − 0 parked − 0 user-only) / 3,600,000 = 0.439098 h. Effort = 0.109414 agent-hours.

Cached input 5632542 + new input 110131 + output 18538 = 5761211 tokens. Cache writes and reasoning are supplemental. No verified billing or estimate.

- report `ee56358267ffdbb7a2d3c18b3614f8276eac0206c03656ad0ad17bd7f1cba17b`
- manifest `c9fb615cb662429ca596349992f572563fdc66f9522e31d15767fd7542b56e73`
- receipts `164cac90fe03011c43bfe8692b956e135ee7df2cccbde698b55faf1c36fd683b`
- scenario `64b56236f4d4035eeaf43b6ef4bc8ecf438c5184a4e6754a2798a2683bc04142`
- case `50233021569142766acbe38680f16449d2770fdd2da5599b5c9be5940b0cab9e`
- ci_delay `0e1ca97193a1a107f5c1ae4d590bec5e7c1af2426d07dd70743357564a531340`
- independent_review `9b07e52df78fb2227d4c5a39e397004b59777fd4e6d75e7c3fe38f36ed18a0c2`
- interruption `d5fdf3af021268d6b859aae92e2a7dc411dae739cb5aab03eb95df159e88807e`
- post_merge_retry `66c8ade8c6e749d60989fbcc1072f25b491e797dcf616bead6855b280290d4a9`

### run1229a · isolated_parallel · PASS

27 comparisons with zero differences. Pickup 1797525147031, inbox acknowledgement 1797527211751 UTC Unix ms. Actual = (1797527211751 − 1797525147031 − 0 parked − 0 user-only) / 3,600,000 = 0.573533 h. Effort = 0.228124 agent-hours.

Cached input 7311335 + new input 151145 + output 51456 = 7513936 tokens. Cache writes and reasoning are supplemental. No verified billing or estimate.

- report `3acb335ea6aa3418e1f092a032fa78fc822dda3bfdfe8a0ac1feb6599d296283`
- manifest `26238b708c74dff79889ea6d521e1eab83757948679cd62b2f865bc983fa5d37`
- receipts `296fa5a1e90a053bb26e2e87541df55257fcac24cebd7bb99add4b532c33b0d7`
- scenario `ac536dc104c51da3fd1efca66a2a81a1f8a8d09d52f2408d1b5fbfe94bbe2a8a`
- case `2740f4ce7805a3b48a268e5542e8acd160c05406449a268380d431178d4e91aa`
- ci_delay `63e74c3f30e2ea1a0c76fd4c8aa57ccc752fcc7958687447e09876c08c9e2d78`
- concurrent_approval `9aa41208f4732774e8de1f86cbad871c0ac6a2148d6f05bca27fe9911ab9808d`
- independent_review `2d95d29ae294d4c7557d0dfbb561ba528deb73a98d43556001c5630c7007fb3e`

### run1230a · shared_batch · PASS

25 comparisons with zero differences. Pickup 1797527313126, inbox acknowledgement 1797530415139 UTC Unix ms. Actual = (1797530415139 − 1797527313126 − 0 parked − 0 user-only) / 3,600,000 = 0.861670 h. Effort = 0.348581 agent-hours.

Cached input 16415792 + new input 331703 + output 79601 = 16827096 tokens. Cache writes and reasoning are supplemental. No verified billing or estimate.

- report `6b356a513c18b3410a50024e73660db09b43703b1c89aef70f0bc820b0a8155d`
- manifest `08c723f8d805d8133c440b9c48821504294b3ca703d62e7b798149de4537340a`
- receipts `eb35fa6888d39c613b3bf19db1e7c716b662448d24d74c007fa8f350072c3379`
- scenario `10b7ba890f6dfdb9061f78792b212d1fc079a6040e6853af00a10084868b16b5`
- case `5a8771441e739f001dcda590a935c5dcc6e31e233fe118da149ee07c15c3f9db`
- ci_delay `712028ca7924417f520174487169f8a33792dff45da1df80ae0b23f2e4a0be0d`
- independent_review `53354cb78410ffadd75b0b5f03044d8d51396a1791c62b8431418fba3089b3c2`

## What passed and what remains unknown

All 76 numerical comparisons matched the independent expected values shown above before rounding. The viewer projections and rounded private board values matched too. There were 322 distinct requests. Negative controls for missing authority, an incomplete suite, repeated evidence and a changed Actual returned HOLD. The original #1228 attempt violated sequential engagement and the corrective run lacked advance assignment overlap authorization. Retain both as HOLD. Neither substitutes for a qualifying run.

- [#1228 follow-up](../../1228/retro/delivery.md) · [PR #1234](https://github.com/kburson/aitm/pull/1234). A real scoped correction after [PR #1233](https://github.com/kburson/aitm/pull/1233). The sender exited 75 after the consumer persisted one acknowledgement, before the report was sealed. The independent observer pinned the pending state. Post-merge recovery reused the acknowledgement without redelivery.
- [#1229](../../1229/retro/delivery.md) · [PR #1235](https://github.com/kburson/aitm/pull/1235). Two isolated workers overlapped by 119407 ms and integrated a verified fixture commit. Approval of the private pilot took 201789 ms during continuous work, with no owner-only deduction. Grant to receipt took 1845193 ms.
- [#1230](../../1230/retro/delivery.md) · [PR #1236](https://github.com/kburson/aitm/pull/1236). Four CI windows, including superseded candidates, were unioned. Both independent review calls were retained. The same worker completed #1231 then #1232. The batch owns shared effort once. Each child's allocation is unknown with unallocated_shared.

Independent witness suite digest `d7ce6e9d8c5861ca22f9e276da7561bfdda44d2ba60dfa6b6dfd7281d3e26423`. Private signing material, provider records and logs remain local. [Installation and prior probes](operational-capture.md) · [Controlled cases](qualification.md). The operator adapter is private, separate from installed wheels, and lacks independent production approval. This exercise does not enable unattended capture in other chats. No live billing authority or complete epic receipt was established.
