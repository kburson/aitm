# Core readiness for #247

December 13, 2026 (Central). **Hold.** Keep #2, #228 and #229 in Planning. #247 can use the historical baselines below for design. Formal Viewer implementation, automatic Actual publication and production adoption remain gated. No change to relationships, estimates or Project Actuals.

## Delivery reconciliation

GitHub and Project 24 showed #456 and every epic from #470 through #491 Completed and Done. [Delivery map](landings.json) records all 22 integration merges plus the separate #72 documentation PR. Each merge was verified on trunk through 1cd252acaace6263338be261bdeccf97d999923b. #491 has two relevant receipts, #1140 for the candidate and #1165 for private qualification. Later #1168 changed SQLite journal handling. These probes concern only the [#72 wheel](https://github.com/kburson/aitm/blob/ee85d9596/docs/release/core-m1.md), rebuilt offline from ad86ece8ca4d7158a35603cf4da48c64007eaecb. SHA-256 83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df matched, as did the requirements digest. The private installation passed uv pip check.

The [December amendment](../../../72/plan/2026-12-12-72-private-qualification.md) deferred publication for #491 and #72. The [C02 and C03 plan](../../../../001/181/plan/2026-11-11-181-slice-c-implementation-plan.md) permits disposable tests. Both child stories still specify post-release qualification. Resolve whether private evidence satisfies that condition before acceptance. No publication or production cutover requested.

## #228 historical replay

Both #227 planning pins passed installed inventory and mapping without blockers. The isolated writer prepared a local declaration for each, previewed, applied to a local bare origin, and replayed on a fresh clone with the same landed commit. Index queries matched exact storage on both readers. All files bound by each migration receipt were recoverable with identical SHA-256. The original parent commit remained intact. The pinned dashboard regenerated identical snapshot and validation bytes from both the original reader and fresh migrated clones at their pre-migration pins.

| Pin | Stories | Events | Input files | Historical result |
| --- | ---: | ---: | ---: | --- |
| 17761cc1928fd916cf32a9c078d4a742bfcb32b8 | 169 | 1,995 | 1,368 | #111 implementation elapsed 774,000 ms. All-phase elapsed Unknown. |
| 3a28d392ad0c5782b1898b387a4ecbc8e694ecb1 | 185 | 2,333 | 1,776 | #181 Partial Actual 10,605,711 ms including direct 13,754 ms. No usage required. |

The first #181 preview refused an uncovered deviation. An actor exception also failed. The six misplaced headers for #201–204 and #209–210 required legacy-bucket-alias in the disposable policy. #111 recorded no deviations. Its original fixture permitted opaque-optional-legacy-events. The retained script uses the bucket allowance for repeat runs.

**Remaining gap.** All 27 digest-verified registrations survive in archived journals and zero appear in the nine new event streams. Even with original registrations, Core's epic receipt reader omits all 56 Partial observations. [Measured comparison](timing.txt). The pinned dashboard holds superseding revisions as unsupported. Archive recovery alone cannot certify a revised, scoped Actual. Before acceptance, qualify the supported mapping for partial intervals, one verified draft alias, proven splits, cross-story correction and interrupted multi-story publication. Preserve old views and hold conflicting or incomplete revisions. Any change to the installed writer or reader requires a separately reviewed candidate and new wheel evidence.

## #229 native timing

Six #227 timing cases matched expected milliseconds using Core activity ingestion and interval union in a fixture harness. Parallel agents gave 11,700,000 ms Actual, 9,900,000 ms elapsed, 8,100,000 ms working wall and 1,800,000 ms owner wait. The unauthenticated case was already held. The harness excludes tool-only rows. These cases cannot establish native provider admission.

Two independent checkouts at bd17cac3706ea591b1d99af82da2308d736f0381 reproduced the same Core readback. #461's effort report has Unknown engagement. #508's registered native recovery gives 170,818 ms from 37 complete agent turns plus one missing marker. Phase is absent. Treat the result as Partial. No claim of full client or host coverage.

Next qualify a scoped native parent and child report with provider proof, draft switches, phase and attempt changes, a review handoff, concurrent actors, open and completed owner waits, tool overlap, idle and unattended execution. Compare a fresh reader with the original, require the epic's own elapsed boundaries and check independence from the implementation clock. Retain Partial or Unknown where evidence is absent. Require independent acceptance before closeout.

## Reproduction

Use a temporary directory outside the project with Python 3.13.9, the private wheel above and pytest 9.2.0. Copy the wheel source's packages/aitm-core/tests directory to tests there. Use a full clone named reader detached at bc8063b66522ed3a27c95d1bb0546f1e73249612 with both planning pins and the December planning object. Export c794b1b0be8b7bb67ba7bb1d530fe8a80296f95b:.aitm/stories/002/227/attachments/qualification.json as q.json. Copy the four scripts alongside reader. Keep assertions enabled.

1. From reader run python ../probe.py and python ../timing.py. Compare with timing.txt. Repeat timing.py from another clone.
2. From the temporary root run python adopt.py story and python adopt.py epic. Pass the two printed directories with /fresh appended to python archive.py. Repeat the snapshot command in probe.py using each fresh directory as the repository while keeping the original pin and cutoff.
3. The pinned dashboard passed all 61 unittest cases. Installed Core passed 20 tests in integration/test_c47.py, test_c48.py and test_v0_cutover.py, including simulated ref transaction interruption on both sides of commit. It passed 117 unit tests across test_c23_activity, test_c25_timing, test_c27, test_epic_metrics, test_attempt_invariants and test_review_turn_ports.

## Agent Cost

| Scope | Cached input tokens | New input tokens | Output tokens | Verified billed cost |
| --- | ---: | ---: | ---: | --- |
| #2 coordination and child intake, shared session | Unknown | Unknown | Unknown | Unknown |

No measured engagement allocation. Keep the earlier planning receipt separate.
