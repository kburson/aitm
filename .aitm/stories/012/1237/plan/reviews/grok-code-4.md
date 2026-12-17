# #1237 · Independent implementation review 4

[PR #1242](https://github.com/kburson/aitm/pull/1242) · [Candidate](https://github.com/kburson/aitm/commit/57b76f6b41da0e582dbc13d89fec5dd18ae1f12a) · [Disposition](implementation.md)

Grok CLI requested `grok-4.7` and reported `grok-4.7-build`. Read-only review of every change since the third whole-branch review, including the prior verdict, accepted design, incremental diff and relevant modules. The whole diff was available for context. No agent delegation, shell or web tools. Only the final response and review metadata are retained here.

- Tree `615edc26a32de84ac86d946540dee956fab219ee`
- Session `01a28669-14e0-7651-9a28-8cd131474ff3`, request `247e8aa9-878c-4b51-8388-20fc1db209b0`, stop `end_turn`
- Cached input 339,968, new input 81,813, output 22,843, reported USD 0.16002712. Billing unknown.

## SHA-256

- candidate.diff `cc50d0028e473e99c6418ca06307977dfe968719c79190999efdc6ad3ff54248`
- request `0ad00c90f98c0ad030faaaee62a478ec59f6908c420e2cc0f99aa2ceca503323`
- context.txt `fc347cd993738f4f23576f7d5dac9df54899d2affc4c5bed0b02b09b590daa78`
- previous.txt `51ae0657eacbd79e7896e5b45d8184adaf3028c2abbc8a7626a8a148038ccaac`
- changes.diff `df7a4f909acd1fa7c62b87fbf7e99f597b034799b4510e34556a8154bb30fc27`

## Reviewer response

I'll review the incremental delta against the prior finding and the design, starting with the review procedure and the current modules.

**ACCEPT**

Scope: the incremental delta from `e13519da146e1d1b45f74716c6c7a793ca65e638` to `615edc26a32de84ac86d946540dee956fab219ee` (`basis.py`, `routes.py` `run_exit` / `reopen`, and `test_reopen_readback_after_reversal`). Prior whole-branch findings were not re-reviewed. Tests were not executed.

The prior exit-readback finding is fixed. With `request.previous` set, `local_basis` keeps `scope.outcome` unless that request’s own slots include `update-blocked`. `reopen` calls `run_exit` only when the close manifest recorded `update-blocked` and this traversal does not select it. `run_exit` leaves the intent’s dependency rows closed, adds the subject back only in the reversal projection, runs `reverse_dependencies` before `verify-readback`, and reads back that projection. Entry still uses `outcome="reopened"` with `previous=None`. A restricted cross-story proposal raises `Hold` before any write; a dependent that already matches the open graph is confirmed and then read back.

No new material defect.
