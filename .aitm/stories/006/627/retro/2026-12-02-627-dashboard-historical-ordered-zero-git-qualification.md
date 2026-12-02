# Historical Dashboard timing qualification

The historical Dashboard parity case now reads the same pinned local Git objects through a development-only dependency. The case retains its historical timing, evidence and subtest assertions. The corrected raw tree listing matches the native NUL-delimited output byte for byte across 1,353 entries. No historical checkout archive was published.

The matched sample went from 346 direct Git starts and 6.34 pytest seconds to zero starts and a median of 0.18 seconds. Dashboard production coverage remained 986 of 2,052 lines and 261 of 754 branches. [Local evidence](https://github.com/kburson/aitm/blob/2f36ad44baae404f9e27d4cf485ecdcba27a76ed/.aitm/stories/006/627/retro/2026-12-02-627-dashboard-historical-ordered-local.md)

Exact draft 529eb262ae6b1480bf751b7e78f95fc11b5f2620 against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge d333cd68f5116718a7793b3a38275a21e112956f and tree 7cb9129bb364aed88b5feb4ddeb42f426c737616. Hosted repository, Core, effort portability and Windows checks passed. Independent exact Grok 4.7 source review and the trusted verifier passed. Hosted Core collected 1,494 unit and 16 integration cases. Usage collected 1,654 unit and 132 integration cases. [Repository CI](https://github.com/kburson/aitm/actions/runs/46835589296) · [Core CI](https://github.com/kburson/aitm/actions/runs/46835589375) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46835589457) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46835589360)

- [Hosted readback](../attachments/2026-12-02-627-dashboard-historical-ordered-qualification/dashboard-historical-ordered-hosted.json)
- [Independent exact source review](../attachments/2026-12-02-627-dashboard-historical-ordered-qualification/dashboard-historical-ordered-source-review.json)
- [Trusted verifier](../attachments/2026-12-02-627-dashboard-historical-ordered-qualification/dashboard-historical-ordered-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-02-627-dashboard-historical-ordered-qualification/dashboard-historical-ordered-engagement.json)
