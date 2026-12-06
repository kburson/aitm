# #866 delivery retrospective

Signed December 5, 2026 by the implementing Codex agent and closure owner at `2026-12-06T05:19:42Z`. Attempt `866-1`. Delivered verdict **Pass** with high confidence in the verified reference behavior and reviewed source mapping.

[Linked PR #1044](https://github.com/kburson/aitm/pull/1044) · [Landed trunk commit](https://github.com/kburson/aitm/commit/7edfa1c103daff45a568c8cbceed817df5e5fa8c) · [Source review](../attachments/delivery/pr-1044-source-review.md) · [Trusted CI receipt](../attachments/delivery/pr-1044-trusted-ci.json)

## Delivery readback

GitHub recorded the merge at `2026-12-06T05:18:49Z`. Remote `trunk` contains merge commit `7edfa1c103daff45a568c8cbceed817df5e5fa8c` with parents `a140ff66a7d87d7f3cd4dad0ff43faf46f8c7c55` and `55f1150e006a921f011387bb499e145228f912e9`. Its tree is exactly `a36d7a14e4a6cc1ae42e44400abc00ba4c8f53c4`, the independently reviewed tree tested by GitHub. The trusted verifier passed the signed evidence. The last pre-merge native admission showed no hold, infrastructure blocker, or queue. The delivery did not affect the deferred native selectors.

The dashboard and documentation follow the accepted design. Explicit assignment and wait evidence reconcile clock time without double counting. The replacement candidate resolved the review findings on boundary types, delivery scope and evidence, estimate scope and timing, and open owner waits. The final candidate added eleven isolated unit tests. The Core unit run passed 1,950 tests and the dashboard and board run passed 116. Chrome reproduced the synthetic reference case with 3 h 30 m clock, 20 m engaged, 3 h 10 m idle, 0.3333 agent-hours, 30 m under estimate, and $2.95 from the test's independently verified billing fixture. The pinned synthetic snapshot digest is `e2264ce843712b25cc1c95987293e564624e2792ce31a114340baaadaa7fa0a5`. The existing Usage and tooling catalog exceeds 8% integration in isolation. This change adds no integration tests.

The first browser readback exposed that the displayed release timestamp padded the fractional seconds beyond millisecond precision. The replacement rendering was checked against the expected millisecond timestamp. Future timing changes should verify the visible timestamp, scope, and coverage next to the projected value.

Real #866 engagement, idle time, and billed cost are Unknown. Native session usage supplies the observed token evidence below. It does not establish a complete activity timeline.

## Agent Cost

| Agent activity | Cached input tokens | New input tokens | Output tokens | Verified billed USD |
| --- | ---: | ---: | ---: | --- |
| Codex delivery | 21,734,656 | 212,267 | 60,144 | Unknown |
| Independent design review | Unknown | Unknown | Unknown | Unknown |
| Independent source and gate-control review | Unknown | Unknown | Unknown | Unknown |
| **Known subtotal** | 21,734,656 | 212,267 | 60,144 | Unknown |

The delivery row uses cumulative native usage for this chat through `2026-12-06T05:19:02.948Z`. The retained token event has SHA-256 `960e75bce0bf4ddd00357866bf389468c7a1e84664044a74760c10d5e912eea7`. Later activity and independent review usage are outside this observed subtotal. New input subtracts provider-reported cache reads from gross input. Output is provider-reported total output.
