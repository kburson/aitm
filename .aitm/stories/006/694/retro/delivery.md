# Git qualification delivery

[Linked PR #886](https://github.com/kburson/aitm/pull/886) landed on trunk
as `4ecdc3de89e6bd3513c6f03508ea1abcca3490e3`, tree
`225ba1fc5a23af2cf92abc92412dcb0e31fd3c21`. Independent and
cross-provider source review, signed candidate CI, the trusted verifier,
and [exact trunk CI attempt 2](https://github.com/kburson/aitm/actions/runs/47278810056/attempts/2)
passed. Independent review authenticated both native archives against the
[exact sweep attempt](https://github.com/kburson/aitm/actions/runs/47279600684/attempts/1)
and checked the exact Linux receipts, including both calibrated binaries.

| Required lane | Git starts | Qualified runtime and scope |
| --- | ---: | --- |
| Linux | 66 | arm64, Git 2.51.2 and 2.43.0, all 11 named witnesses |
| macOS | 25 | macOS 26.7.2 arm64, Apple Git 2.50.1, G02 5, G03 private fetch 6, G06 leased push 9, R02 hook 5 |
| Windows | 9 | Windows Server 2025 AMD64, Git 2.56.1.windows.1, calibrated installed NTFS witness |
| **Combined** | **100** | Every named witness had fewer than ten starts |

The [Linux workflow receipts](../plan/approved-roster-linux-4ecdc3de.md)
account for 4,901 tests, including collection, setup, teardown and
descendants, with zero Git starts and zero failed execs.

The native file-transport witnesses cover SHA-1 and actual Git helpers.
The earlier broad-roster 161-start result and its Apple overages remain
in the [historical evidence](../plan/hosted-darwin-matched-matrix.md).
The qualified exact source is the landed #886 commit. Optional Apple
diagnostics #874–#876 retain their own scope and evidence. The full
[matched receipt index](matched-qualification.json) records runtime
identities and receipt digests.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| #863 G02 review | 0 | 28,886 | 3,037 | 25.094 s | Dedicated receipt |
| #868 observer reviews | 57,022 | 39,124 | 21,035 | 166.233 s | Two dedicated receipts |
| #877 trigger review | 46,699 | 7,442 | 2,612 | 21.494 s | Dedicated receipt |
| #878 sweep reviews | 40,432 | 48,825 | 10,581 | 79.218 s | Three dedicated receipts |
| #885 qualification reviews | 40,432 | 18,017 | 12,533 | 96.332 s | Two dedicated receipts |
| Implementation, qualification analysis and delivery | Unknown | Unknown | Unknown | Unknown | Shared turn attribution unavailable |

Aggregate Actual is **0.1079 observed agent-hours (Partial)** across
those dedicated reviews. New input includes cache creation. Billed cost
is unknown.
