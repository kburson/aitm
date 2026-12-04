# Delivery sign-off

Codex signed off on 2026-12-04 after verifying [PR #1037](https://github.com/kburson/aitm/pull/1037)
and exact landed trunk `571cdea564531944003381e51b64573d1c5da4b8`. The landed tree
`6260d4224be15cf337c702f681be0357a3294530` matches the independently
reviewed, cross-provider reviewed and signed candidate tree. The candidate
[trusted verifier receipt](../plan/trusted-verifier.json) passed.
[Exact landed Linux CI](https://github.com/kburson/aitm/actions/runs/47370808341) passed at `2026-12-04T16:01:51Z`.

Ordinary delivery now reconciles authentic native sweep attempts before
admission and acceptance. The toolkit preserves the original request and
records new observations beside it. A verified test failure holds ordinary
work until passing evidence covers the failed tests on trunk containing
the named repair. The manual delivery checklist links these entry points.

The [first reconciliation case from #878](../../878/retro/deferred-native-validation.md)
verified the Windows observer artifact. Its macOS filesystem, Windows
wheel and Windows NTFS selectors stay pending. The
[deferred Windows observer receipt](native-validation/ab3e5b093480502733efecb618ab12c078ae106bd0974b697983cdb6933318f4/request.json)
for #879 was registered after landing and linked from the PR and issue.
The receipt schedules `2026-12-04T23:41:00Z` in the existing native sweep.

Twenty-five Python 3.13 Linux fixtures and 1,043 local tooling tests passed.
Early candidate reviews uncovered gaps in admission freshness, repair
replay, mixed evidence, and recovery after workflow definition changes.
Each was reproduced and corrected before the final exact reviews.
Same-timestamp observations can still briefly show an older infrastructure
entry in triage. [Review dispositions](../plan/source-review.md).

## Agent Cost

| Scope | Cached input tokens | New input tokens | Output tokens | Observed elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| First cross-provider source review | 658 | 23,897 | 19,715 | 149.426 s | Failed candidate review |
| Cross-provider source rereview | 2,451 | 22,905 | 16,783 | 129.277 s | Failed candidate review |
| Cross-provider admission and mixed failure review | 2,451 | 26,604 | 10,216 | 82.818 s | Superseded passing candidate |
| Cross-provider evidence recovery review | 2,451 | 17,863 | 6,490 | 51.747 s | Superseded passing candidate |
| Final cross-provider source review | 2,451 | 18,012 | 6,695 | 51.465 s | Exact landed candidate |
| Known subtotal | 10,462 | 109,281 | 59,899 | 464.733 s | Dedicated provider receipts |
| Implementation, independent source reviews and delivery | Unknown | Unknown | Unknown | Unknown | Story-level attribution unavailable |

Actual is **0.1291 observed agent-hours (Partial)** from the five dedicated
cross-provider reviews. New input includes cache creation. Billed cost is
Unknown.
