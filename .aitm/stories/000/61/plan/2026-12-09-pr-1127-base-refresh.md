# C65 base refresh

All four named tests and 115 affected tests passed locally. The original candidate passed authenticated Core CI and independent source acceptance. [Original source acceptance](reviews/2026-12-09-pr-1127-source-original-base.md)

After #59 landed, the refreshed candidate `02fe5366ac7a8d1332ea65647aa62de9a0931137` retained the C65 file blob `68ec881b9139803aa80cb10ab4ec99845bf3e8a5` and the original stable patch identity. The base added #59's separate qualification suite. The refreshed Core run passed. Generic CI attempts encountered the existing Usage inventory failure on the candidate and its baseline. The full generic rerun remains in progress, and exact landing requires a passing trusted verifier and independent acceptance. [Refreshed Core run](2026-12-09-pr-1127-core-refreshed.json) · [Generic CI](https://github.com/kburson/aitm/actions/runs/48457872106)
