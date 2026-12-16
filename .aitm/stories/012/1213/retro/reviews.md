# Independent reviews of PR 1214

The registered peer-review primary was unavailable (APR_PRIMARY_AUTHORITY_UNAVAILABLE).
Two independent Codex reviewers reviewed the combined candidate against 0b66a462a.
These are coordinator summaries of the returned findings.

Both reviews blocked 3c32a06a6. The committed manifest assigned the CLI selector
twice. The matrix verifier also accepted absent digest fields. The first
[hosted wheel job](https://github.com/kburson/aitm/actions/runs/49824655376/job/153516424074)
confirmed the manifest error. Three additional cases reproduced the findings locally.

## Disposition at 7d8a179abd6b0280d56f3bd3e4ce482ca152b003

Tree a314a3ce35acec12879b1a4eb595120ce93d76c3 includes draft 1169 through d9ac26c58.
The CLI appears once and runs in both profiles. Both profiles require all four
SHA-256 digests. Accept both findings as fixed.

- SAR passed after rechecking the selectors and validations and running diff checks.
- XPR passed on the isolated candidate with 62 tests passing and one supplied-wheel
  test deferred to hosted CI. Injection verified the inclusive 8% cap, rejection
  of 8.01%, conservative PR denominator and actual scheduled union. The reviewer
  confirmed the Linux story path and two-host full and release requirements.

## Recheck at 3964d93631c94dbd1e7b4f2a37ea3138e049a046

The Linux wheel ran in 115 seconds. The [comparison job](https://github.com/kburson/aitm/actions/runs/49824908002)
failed because a single pattern match extracted directly to the parent folder.
Each host now has an explicit artifact name and destination. Both independent
reviewers passed tree c9fc2344ff1d55f3c3c234936232bddb627460f7. XPR replayed
the prior hosted report without modification and a two-host full fixture.
Accept the corrections subject to hosted confirmation.
