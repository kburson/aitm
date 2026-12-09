# Native verification of the #1088 replacement

The test-only intermediate head `0675bc2b331de41a62a68cbbbe0ffea648c86294` passed the managed installed test. Its format-only test reached the genuine generation-3 Review before a replay assertion expected the inner validation error as the top-level message. That candidate remained a draft and did not enter source review.

Exact replacement `528a8c6f75718804e09e198b1746af2461a4d5c7`, tree `03d704341fa90de7a99b63a960423c076c01a35c`, passes both installed cases. Format-only took 380.07 seconds and includes byte drift before intake and after effective review, rework and generation-3 custody, and rehashed Review/rebound/commit/tree attacks against the exact journal. Managed took 280.48 seconds and uses a genuine C35 execution before removing its receipt and asserting no resumption or mutation. Independent local verification passed 3,391 Core unit tests, all 87 required line and branch coverage checks, Ruff and diff whitespace.

The existing authorize callback refused the three reported failure types under direct regression tests. The replacement changes only the Spike unit and integration tests. The initial source review and disposition remain in this directory.
