# C17 and C74 workspace publication qualification

The two replacement unit tests passed three matched coverage-off samples with zero Git starts or executable attempts, at a median pytest wall of 0.39 seconds. The two legacy cases took 203.63 seconds and used 12,330 direct and 518 descendant Git starts. The replacements passed the Git-exec denial control. Core unit-only covered lines increased by 295 and branches by 115 under the same product scope. [Accepted plan and local evidence](https://github.com/kburson/aitm/blob/3b01cb0bd5aeeb2b01dc6960abe0c9225847ba3e/.aitm/stories/006/627/retro/2026-12-01-627-workspace-local.md)

Draft #628 head 579ab24b576bebe8ada7daad7a557a3e8b029a16 against base a506d168498595d62bb7cc8ca36ad869e87065cd tested as merge acd35b7c54f9275c00c35b637ced37123cdb66df and tree c73f1e87042a6cc8a68b8e48dfd475cd01e3bf72. Both hosted workflows, exact independent Grok 4.7 source review and the verifier from the exact base passed. Core counted 1,416 unit and 93 integration cases, 6.16% integration. Usage counted 1,644 unit and 142 integration cases, 7.95% integration. Both hosted unit floors and strict integration caps passed. The hosted Usage run covered one fewer line than the C30 run, with the same denominators and branch count. The CI results retained the existing coverage gates. [Repository CI](https://github.com/kburson/aitm/actions/runs/46797920562) · [Core CI](https://github.com/kburson/aitm/actions/runs/46797920573)

The exact same candidate's C09 baseline passed seven legacy workflows in 197.45 seconds and recorded 11,073 direct and 638 descendant starts. The suite budget remains open. #627 stays in Dev and #628 stays draft.

- [Hosted readback](../attachments/2026-12-01-627-workspace-qualification/workspace-hosted.json)
- [Independent exact source review](../attachments/2026-12-01-627-workspace-qualification/workspace-source-review.json)
- [Trusted verifier](../attachments/2026-12-01-627-workspace-qualification/workspace-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-01-627-workspace-qualification/workspace-engagement.json)
