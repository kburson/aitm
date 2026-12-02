# Uncapped macOS Git-start readback after C71

All nine coverage-off macOS scopes completed at exact draft eac81d706e196c6b268dacae08b109cf4f393b25. Core collected 1,510 product cases, with 1,495 unit and 15 integration, and passed eight tooling cases. Usage passed 1,779 product cases with one Linux-only skip. Repository tooling passed 852 cases plus 84 subtests. Native macOS passed 39 cases. The Core suite had one Linux-specific skip.

The full sweep attributed all 879 Git starts, with 877 direct and 2 descendants. TIA controls accounted for 861. Genuine C08, C24 and TIA adapter checks accounted for eight, two and eight respectively. The C71 replacement and every other measured case recorded zero Git starts. The full suite still exceeds the 100-start limit.

| Case over five seconds | Total seconds |
| --- | ---: |
| `test_owned_launchagent_and_recoverable_upgrade` | 24.397 |
| `test_installed_scope_launcher_upgrade_preserves_old_receipt_and_queues` | 11.548 |
| `test_portable_supervisor_reaps_owned_service_across_controllers` | 6.360 |

The observer records process-to-collection and per-test setup, call and teardown intervals. Git counts use Trace2, Python auditing and timing attribution. The Python probe was not preloaded into arbitrary descendants, and a Git subprocess that clears its inherited Trace2 environment could escape observation. The repository scope stubbed the GitHub CLI for credential-free attestation tests. The C36 scope enabled the loopback wheel server and actual containment. Published action times are in UTC. Active agent time is unknown.

- [Full scope totals](../attachments/2026-12-02-627-macos-cap-readback-after-c71/full-scope.json)
- [Cases longer than five seconds](../attachments/2026-12-02-627-macos-cap-readback-after-c71/over-five-seconds.csv)
