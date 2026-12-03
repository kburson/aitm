# G11 native leased file transport budget

[PR #824](https://github.com/kburson/aitm/pull/824) merged as `a535d8aabd62f43103848d072d90d19b025cb6a3`. The landed tree `e0c8935a9d93be0df83a7979cc984a8b82f3f4cb` equals the signed and independently reviewed candidate tree. The required calibrated Linux Core run measured the exact candidate merge `603d6cfb8de4fb7946027ac72ce5262fff554909`. [Linux process receipts](https://github.com/kburson/aitm/actions/runs/47107005636) · [Signed candidate](https://github.com/kburson/aitm/actions/runs/47107005815/attempts/1).

| Named receipt | Git runtime | Setup | Call | Teardown | Total | Git descendants |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| G03 file observation and fetch | Git 2.56.1 on x86-64 Ubuntu | 2 | 7 | 0 | 9 | 3 |
| G11 successful lease, stale lease, winner readback | Git 2.56.1 on x86-64 Ubuntu | 6 | 3 | 0 | 9 | 6 |

Both receipts use the SHA-1 fixture, with zero failed execs. The shared fixture's genuine successful update and native pack/connectivity helpers count in setup. The test then attempts a different commit with the prior lease, rejects it, and reads the exact winning ref through the same selected file endpoint. This includes an actual receiver object transfer and authoritative native Git server readback. The selected runtime pins read, push, and fetch to the supplied file endpoint and requires Git's explicit file-protocol grant. Native configured URL resolution remains available through the configured route.

Local Trace2 diagnostics separately saw nine G11 starts on Apple Git 2.54.0 and Homebrew Git 2.42.1. The x86-64 Ubuntu receipt is calibrated full witness evidence. The Darwin trace counts are bounded local diagnostics, and cannot establish complete kernel-level lifecycle accounting. The installed Darwin `ktrace info` probe could not read tracing information. The local `eslogger` manual requires super-user privileges and Full Disk Access, and its supported event names include exec, fork and exit. Complete macOS observation still needs an approved observer and host. The full required-lane 100-start cap remains open. No live network Git or GitHub API qualification was run.
