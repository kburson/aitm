# Exact live REST qualification

Candidate head `ed55c9fb65f9832cd836042bc4fb55c3ef098a88` and tree `d7cb4a27f603be200a35039911980f410bab1f82` on trunk base `7b49670f3cd8e93a1413f34f6c0ffb0be543668b`. The exact apply manifest digest was `2459bbfa7e37a52f8de99aaff52da118ce3c38a476cbe765da7452190c639269`. The witness used the existing account and selected GitHub CLI 2.97.0 with executable SHA-256 `6a2ab5fa89553eac1f0df50a26a5eaeea9a665d8971f5a51b32487b72c708f5c`, CPython 3.13.9, and Darwin arm64 (25.6.0).

| Witness | Observed result |
| --- | --- |
| Approved repository, workflow attempt, two paginated job responses, exact bounded ZIP, existing advisory, missing resource | Six authenticated reads passed |
| Advisory body-only PATCH and readback | Exact mutation passed |
| Restore and readback | Original body bytes and preserved metadata verified |
| Authenticated PATCH under archived-repository policy | Typed authorization with HTTP 403 |
| Repository and issue after the refusal | Unarchived private repository, original lock state, unchanged issue revision and exact original body verified |

The qualification entry point exited 0 and reported qualified with verified cleanup. Independent readback rechecked the private repository, archive flag and advisory body digest. The bounded repository-policy denial proves the authenticated refusal through the selected runtime. The focused final suite passed 207 tests. [PR #773](https://github.com/kburson/aitm/pull/773)

The hosted trigger refresh `8c9f3b886f3b2c22917aebdedec753d153341d6c` has the identical reviewed tree and empty source diff. The complete live run passed again on that head with verified cleanup.
