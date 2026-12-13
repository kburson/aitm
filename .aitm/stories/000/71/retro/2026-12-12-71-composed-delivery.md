# #71 Exact Core source integration

The read-only release checker landed through PR #1164 and composed source PR #1140. The landed trunk commit is `ad86ece8ca4d7158a35603cf4da48c64007eaecb` and its tree `dd806e33ff4ecf0d81ee6c017eadf8b9ca87165f` is the reviewed and tested tree. The trunk composition includes all four verified prerequisite deliveries and the exact #71 leaf merge. Its README and external-call policy preserve the valid changes from both histories. [Leaf PR](https://github.com/kburson/aitm/pull/1164) · [Trunk PR](https://github.com/kburson/aitm/pull/1140) · [Independent composed source review](../plan/reviews/2026-12-12-71-exact-trunk-source-review.md)

Both hosted installed-wheel suites passed on the composed tree. The trusted CI and protected integration and coverage checks passed. The integration fraction was 570 of 9,578 tests (5.95%). The hosted checker fixture run passed with live qualification lanes skipped. [Ordinary exact CI](https://github.com/kburson/aitm/actions/runs/49048197593/attempts/1) · [Core matrix](https://github.com/kburson/aitm/actions/runs/49048197654) · [Coverage gate](https://github.com/kburson/aitm/actions/runs/49048197609)

The authenticated read-only run from the actual landed source built Core 0.1.0. Wheel SHA-256 is `83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df`. The wheel and recipe are byte-identical to the two hosted qualification inputs. This handoff supplies the version, source and hash for separate #72 release authorization. [Landed candidate run](https://github.com/kburson/aitm/actions/runs/49052214053) · [Complete source and candidate receipt](2026-12-12-71-composed-delivery.json)

Project 24 Actual remains blank because there is no complete verified delivery timeline for this story.

## Agent Cost

| Turn | Cached input | New input | Output | Verified billed USD |
| --- | ---: | ---: | ---: | ---: |
| Author through the closeout snapshot | 71,112,320 | 135,819 | 81,765 | Unknown |
| Composed trunk source review, turn 1 | 1,099,776 | 63,837 | 9,123 | Unknown |
| Design and plan review, turn 1 | 701,440 | 58,558 | 5,539 | Unknown |
| Design and plan review, turn 2 | 582,016 | 17,893 | 2,624 | Unknown |
| Leaf source review, turn 1 | 1,313,280 | 57,032 | 8,177 | Unknown |
| Leaf source review, turn 2 | 411,520 | 4,100 | 2,360 | Unknown |

The [observed token records](2026-12-12-71-observed-agent-usage.json) come from native Codex counters. The author snapshot precedes the end of the turn. Billed amounts were unavailable.
