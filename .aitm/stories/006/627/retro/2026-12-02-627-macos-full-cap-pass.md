# Uncapped macOS Git-start readback after TIA controls

All nine coverage-off macOS scopes completed at exact draft db45e9a106695210efe03131bc68789440cd4d28. Core collected 1,510 product cases, with 1,495 unit and 15 integration, and passed eight tooling cases. Usage passed 1,779 product cases with one Linux-only skip. Repository tooling passed 852 cases plus 84 subtests. Native macOS passed 39 cases. The Core suite had one Linux-specific skip.

The full sweep attributed all 18 Git starts, with 16 direct and 2 descendants. Genuine C08, C24 and TIA adapter checks accounted for eight, two and eight respectively. Every measured workflow case recorded zero Git starts. The 100-start suite limit and the fewer-than-ten per-endpoint limit both pass.

| Case over five seconds | Total seconds |
| --- | ---: |
| `test_owned_launchagent_and_recoverable_upgrade` | 26.073 |
| `test_installed_scope_launcher_upgrade_preserves_old_receipt_and_queues` | 12.658 |
| `test_portable_supervisor_reaps_owned_service_across_controllers` | 7.031 |
| `test_installed_entrypoint` | 5.627 |
| `test_real_service_crash_enrollment_and_private_state` | 5.151 |

The observer records process-to-collection and per-test setup, call and teardown intervals. Git counts use Trace2, Python auditing and timing attribution. The Python probe was not preloaded into arbitrary descendants, and a Git subprocess that clears its inherited Trace2 environment could escape observation. The repository scope stubbed the GitHub CLI for credential-free attestation tests. The C36 scope enabled the loopback wheel server and actual containment. Published action times are in UTC. Active agent time is unknown.

- [Full scope totals](../attachments/2026-12-02-627-macos-full-cap-pass/full-scope.json)
- [Cases longer than five seconds](../attachments/2026-12-02-627-macos-full-cap-pass/over-five-seconds.csv)
