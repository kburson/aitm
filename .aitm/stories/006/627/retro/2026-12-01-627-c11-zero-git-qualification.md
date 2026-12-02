# C11 bootstrap and adoption qualification

C11 moved six workflow cases to Core unit tests while preserving local recovery, ref rejection, hosted publication and adoption, replacement staging, and issuer reconfiguration. Legacy tests used 4,149 direct and 232 descendant Git starts and took 75.07 seconds. The replacements passed Git-exec denial and ran with zero Git starts or audited process attempts in three samples, at a 0.34-second median. Fresh matching Core unit coverage gained 563 lines and 199 branches. The local evidence includes both plan dispositions and the exact recovery plan accepted before editing. [Accepted plan and local observations](https://github.com/kburson/aitm/blob/8529471a88ee77dc2f194de6918e593ae0e4cae6/.aitm/stories/006/627/retro/2026-12-01-627-c11-local.md)

Exact draft #628 head 080a319f28a4fea628df5e3b11c9772405ebd186 against a506d168498595d62bb7cc8ca36ad869e87065cd tested as merge 60cf3ff5be7e820ecb7f1574020a5409afb30eec and tree c22517cd6dad3835db5117ce764f96343f4b4b9d. Both hosted workflows passed. Independent Grok 4.7 source review and the authenticated exact-base verifier passed for the same reviewed tree. Hosted Core counted 1,434 unit and 75 integration cases, 4.97% integration. Usage counted 1,644 unit and 142 integration cases, 7.95% integration. Both hosted unit floors and strict integration caps passed. [Repository CI](https://github.com/kburson/aitm/actions/runs/46804014103) · [Core CI](https://github.com/kburson/aitm/actions/runs/46804013994)

The current draft's C08 refresh tests recorded 3,980 direct and 420 descendant starts over seven cases in a fresh 68.23-second run. The full-suite limit remains open. #627 stays in Dev and #628 stays draft.

- [Hosted readback](../attachments/2026-12-01-627-c11-qualification/c11-hosted.json)
- [Exact source review](../attachments/2026-12-01-627-c11-qualification/c11-source-review.json)
- [Trusted verifier](../attachments/2026-12-01-627-c11-qualification/c11-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-01-627-c11-qualification/c11-engagement.json)
