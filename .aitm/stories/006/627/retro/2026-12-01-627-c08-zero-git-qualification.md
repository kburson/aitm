# C08 anchored refresh qualification

The C08 refactor moves seven refresh and CLI workflow cases to the unit lane. Three replacement runs recorded zero direct or descendant Git starts, with a 0.19-second median. The exact legacy cases used 3,980 direct and 420 descendant starts in 68.23 seconds. The replacement passed Git-exec denial. The independent real Git adapter case exercised linked checkout porcelain and the ref transaction in 0.41 seconds with six direct and two descendant starts. Fresh unit-only coverage gained 47 lines and 20 branches. [Exact plan and local observations](https://github.com/kburson/aitm/blob/2ce068468dfce746fd37f62625e338b679b5d155/.aitm/stories/006/627/retro/2026-12-01-627-c08-local.md)

Exact draft #628 head a8d107d3d5db269e8ef1510c77e62f2256734e0c against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge e4122fa41d0679a825406a9d94f2257f27c9c8c1 and tree 499ffd92b6d29f9dd8616c943a4e6dcaedacf298. Both hosted workflows and the trusted verifier from the exact base passed. The first source review reported that the old topology fixture lost its Repository import. The exact file retained the import at line 10 and used it at line 118. C34's unchanged legacy case passed using that fixture on the same head. The independent recovery source review accepted the unchanged exact tree. Core CI collected 1,441 unit and 69 integration cases, 4.57% integration. Usage collected 1,644 unit and 142 integration cases, 7.95% integration. Both hosted floors and strict caps passed. [Repository CI](https://github.com/kburson/aitm/actions/runs/46805244041) · [Core CI](https://github.com/kburson/aitm/actions/runs/46805243954)

The next C34 legacy provisioning test registered 3,987 direct and 161 descendant Git starts in 62.01 seconds. The full-suite limit remains open. #627 stays in Dev and #628 stays draft.

- [Hosted readback](../attachments/2026-12-01-627-c08-qualification/c08-hosted.json)
- [Initial independent verdict](../attachments/2026-12-01-627-c08-qualification/c08-initial-source-review.json) and [accepted recovery](../attachments/2026-12-01-627-c08-qualification/c08-source-review.json)
- [Trusted verifier](../attachments/2026-12-01-627-c08-qualification/c08-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-01-627-c08-qualification/c08-engagement.json)
