# #1458 · Local connection review record

The approved 19-hour allocation covers the production connection. Activation, the actual delivery pair, hosted proof, account changes, push and PR remain outside this pass. Keep #1458 open.

Implementation on local branch `codex/1458-production-connection`, commit `079843fe98e5e4c0e7ae6ac49433875c7ad1b2b0`. The full diff against `472dea82899fd2ee66372bb458ecd3c8c243555a` matches the reviewed SHA-256 `62f808c9ace1891a3513eaf22823d2896469f2b946d202524114f00f37e1809a`. No code or planning ref was pushed.

## Review sequence

Codex authored and responded. Grok 4.7 High reviewed directly in fresh target sessions with tools, delegation, memory and search disabled. This is declared-manual assurance. Each review had a 20-round limit. The original design and plan passed after 5 and 2 rounds. The issuance correction required renewed reviews. Both renewed artifacts passed on the first round. The exact local results passed with no findings. All five portable bundles reconstructed the reviewed bytes.

- [Accepted design](../design/connection.md) · [renewed review](../design/connection-xpr-issuance/validation.txt) · [prior review](../design/connection-xpr/validation.txt)
- [Accepted plan](connection.md) · [renewed review](connection-xpr-issuance/validation.txt) · [prior review](connection-xpr/validation.txt)
- [Local results](connection-results.md) · [verdict](connection-results-xpr/reviewer-response-1.md) · [review validation](connection-results-xpr/validation.txt)

The first results transfer exceeded the CLI single-message limit. It returned no verdict and received no credit. Its input and sanitized reply are retained. The independent retry used two messages in one fresh session. [Context](connection-results-xpr/context-1.md) contains the approved artifacts and product diff. [Second message](connection-results-xpr/request-1.md) contains the result, test diff and evidence. Both parts are required. Receiving context was not an acceptance. Raw session identifiers, logs, temporary authority and private journals stay local.

## Reproduction

[Reviewed fixture result](connection-evidence/check.txt) · [Additional clean repeat](connection-evidence/confirmation/check.txt). The repeat ran during review and is supplemental, outside the reviewed result. No new hosted or complete adoption claim.

For the recorded macOS sandbox procedure use a fresh empty private directory D, its empty home subdirectory, a clean checkout B of the listed candidate, Z pointing to a Python 3.13.9 bin directory and W containing only the pinned Core wheel. Export those four absolute paths. Copy the contents of connection-evidence to D. Use the existing offline uv cache. The rebuild script clears D/current, so never point D at an existing installation. Run `bash "$D/rebuild"` from B/packages/aitm-github. Use `bash "$D/current-suite"`, `bash "$D/current-replay" clean`, then `python3 checkproof.py clean` from D. Scripts create synthetic keys outside the checkout. Expect distinct commit and key hashes on each run. Keep all generated keys private.

## Agent cost

Recorded from 2026-12-27T00:37:30+00:00 to 2026-12-27T01:34:11+00:00. Wall time 0.945 h includes waits. All direct Grok calls together took 0.661 h including overlapping reviews and the failed transfer. A deliberately conservative combined charge, counting reviewer time again on top of elapsed time, is 1.605 agent-hours through this measurement. No exact Codex active-time meter is available.

| Role | Cached input | New input | Output | Reported USD |
| --- | ---: | ---: | ---: | ---: |
| Codex author | unknown | unknown | unknown | unknown |
| Grok 4.7 High reviewer, 12 calls | 352640 | 303272 | 208275 | 0.69105476 |

Token figures use the CLI's separate cache-read and input categories. No estimate of unreported costs is included.
