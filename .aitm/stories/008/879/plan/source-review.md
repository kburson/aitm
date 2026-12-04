# #879 exact source reviews

[PR #1037](https://github.com/kburson/aitm/pull/1037) targets trunk base
`d8934f544bc54f203f499b5ce354c7cb0f9ae915`.

| Candidate | Independent verdict | Disposition |
| --- | --- | --- |
| `ddcd4670420c73b8c74ad2b7987fca1fd3bb455c` | FAIL | Integrated fresh admission into the manual checklist and command. Bound ledger records to their receipts, verified identical repair replays and separated setup failures and observed NTFS failures. |
| `08461a4d376146ba146468e0437e91cddaf84af8` | FAIL | Retained verified outcomes when an unrelated report cannot be retrieved. |
| `1dfe2d8429486edae24847c27f2a7c9e9b63d19c` | FAIL | Surfaced latest infrastructure findings independently of prior receipt coverage. |
| `aaa3777926ef6b020cb1b3f6537e3be1a7c06afa` | PASS | All previous regressions reproduced and covered. Twenty fixtures passed from an archive of the exact candidate. |

The passing tree is `8510f04f83fe7c707d4b899e0fe0226a046b8680`. The independent source review used the manual
off-platform route. The registered primary reported `APR_PRIMARY_AUTHORITY_UNAVAILABLE`.
Native runtime evidence remains deferred for the three outstanding routine
selectors on #878.
