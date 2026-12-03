# Same-account GraphQL evidence

Candidate head `9878b0efd111630492fc2bfded78c7d79be7a702` on trunk base `abea3b3bfd2ea622a0c00f4e7ab3e0c1011d9ee6`. The local targeted suite passed 101 tests and 41 subtests. The selected adapter exercised real cursors, issue field set/clear, dependency add/remove and expected-head branch commits using the existing account's CLI session. Readback verified the original field, dependency and file bytes after the compensating commit.

Scope digest `6a38d882cf83453e9421d0defa42349b4918080f44ebf691a01e31b1030a9807`. Exact-candidate review, signed/trunk CI and cleanup of the disposable repository remain open. [GraphQL preparation PR](https://github.com/kburson/aitm/pull/775)

The local witness ran on macOS 26.6.2 arm64 with CPython 3.13.9 and GitHub CLI 2.97.0. The selected CLI SHA-256 was `6a2ab5fa89553eac1f0df50a26a5eaeea9a665d8971f5a51b32487b72c708f5c`. The disposable branch started at `cd56945a23f3d89eb2be77e8e2becc93bcb61158` and was restored at `e4cbee7512e4247ed4de159ab6d88e7cda92a501`. The qualified result requires the actual stale write to surface as a typed stale-head error, followed by exact restoration. An independent Git fetch and diff confirmed the restored file bytes.
