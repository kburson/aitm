# TIA working-tree report sandbox qualification

The 25 report workflows retain real local filesystem capture, exact object identity, selector and inventory custody, staged/unstaged behavior, drift, and report authority validation. The same-host test run moved from 46.26 pytest seconds with 2,434 direct and 28 descendant Git starts to a 0.36-second median with zero Git and audited process attempts. The same two production TIA files in the coverage-only runs showed a decrease of 23 lines and 10 branches, confined to the native pipe runner. The three legacy exact CLI cases remain a separate measured scope and accounted for 38 starts. [Local evidence](https://github.com/kburson/aitm/blob/83bd743f6c9b734a995a6159f067e9bbe13b5fd2/.aitm/stories/006/627/retro/2026-12-02-627-tia-report-local.md)

Exact head 835d447fecf333b8c65b940508e7cd703d34a353 against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge 1d15502ebfa812939452af3fb76698b9e1b260b3 and tree 273bd6c247bc85a1a8cc69dbcacb916e9f1b49b5. All four hosted workflows, independent source review and the trusted exact-base verifier passed. Hosted split remains Core 1,494 unit and 16 integration, Usage 1,654 unit and 132 integration. [Repository CI](https://github.com/kburson/aitm/actions/runs/46826745649) · [Core CI](https://github.com/kburson/aitm/actions/runs/46826746200) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46826745621) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46826745645)

C71 and repository tooling still include legacy workflows. #627 remains Dev and #628 remains draft.

- [Hosted readback](../attachments/2026-12-02-627-tia-report-qualification/tia-report-hosted.json)
- [Independent exact source review](../attachments/2026-12-02-627-tia-report-qualification/tia-report-source-review.json)
- [Trusted verifier](../attachments/2026-12-02-627-tia-report-qualification/tia-report-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-02-627-tia-report-qualification/tia-report-engagement.json)
