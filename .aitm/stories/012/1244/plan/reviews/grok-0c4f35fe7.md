# #1244 · Grok 4.7 source review of 0c4f35fe7

Independent CLI review with grok-4.7-build. Session `01a2870d-1cdb-74c0-b92c-f1c7debb9a05`. Request SHA-256 `dce43b524c94aaa13d0d219e31029340d0c2215502950ebb7768db22a4ee9708`.

**ACCEPT**

No blocking findings on the #1244 diff.

The private build stays off the live launchers: the install is into a revision-scoped directory, the CLI probe and interruption run only under a scratch `HOME`, and the manifest is written only after the Usage content hash and launcher targets still match the pre-run record. Missing wheels, the wrong interpreter, a non-`0.2.0` provider, and an import outside the private site packages all fail in `verify` before any scratch switch. The five new tests are the ones in `tools/ci/tests/test_self_adoption.py`, and the shared housekeeping additions are the lookup types and the `Hold`/`Unavailable` contract only.
