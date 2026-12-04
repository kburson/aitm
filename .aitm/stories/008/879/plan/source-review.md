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

## Follow-up reviews and dispositions

- Claude Sonnet 5.5 returned FAIL on `1dfe2d8429486edae24847c27f2a7c9e9b63d19c`
  and `aaa3777926ef6b020cb1b3f6537e3be1a7c06afa`. Ordinary admission could
  continue through an authentication failure or unreviewed selector
  definition. A call assertion and teardown error on the same testcase
  could also hide the assertion. The replacement distinguishes unavailable
  admission evidence, verifies definitions per platform, and retains the
  assertion. The cross-provider review of `2b15d580d7b3ad18b5f37d386be5771628b2aaa6`
  passed those changes.
- Independent review of `2b15d580d7b3ad18b5f37d386be5771628b2aaa6`
  and `9c1c7cc9e86581a94cdc3c6d84f049b7da7356f7` found that older
  definition changes could remain unresolved after newer coverage.
  A newer verified result for the same request and selector resolves the
  earlier unverified definition. Reviewed missing workflow paths enter that
  same history. A verified test failure still requires explicit repair.
- Independent review **PASS** on `4b18453f6da5b65aaefa221261a8cd55490df9d7`,
  tree `6260d4224be15cf337c702f681be0357a3294530`. All 25 fixtures passed
  from an archive of that exact candidate. The review separately verified
  recovery after a historical rename, preservation of Darwin evidence when
  a Windows child workflow is missing, and an unavailable decision on a
  provider 403.

The exact candidate passed 25 focused fixtures with Python 3.13 on Linux and
1,043 local tooling tests. [Candidate CI](https://github.com/kburson/aitm/actions/runs/47369856215)
and [Core verification](https://github.com/kburson/aitm/actions/runs/47369856186)
cover that candidate.

Claude Sonnet 5.5 **PASS** on the same final head and tree. It verified that
ordinary admission distinguishes an active hold from unavailable evidence,
older unverified selector definitions can be superseded, the parent
workflow is checked before child definitions, and a confirmed missing
definition enters the recoverable unverified path. It also confirmed
selector isolation, mixed test failure and teardown handling, observer
result requirements, and explicit repair clearing.

A nonblocking display limitation remains when two observations from an
attempt share the provider timestamp and report different infrastructure
outcomes. Triage can briefly show the older infrastructure entry. The
verified hold and admission decisions use their own evidence.

The workflow pins were checked against the exact trunk Git blobs. The
selector fixtures and live #878 readback were run independently of the
cross-provider source review.
