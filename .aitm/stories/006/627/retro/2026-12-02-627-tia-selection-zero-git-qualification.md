# TIA selection workflow qualification

All 53 existing selection tests retain production snapshot parsing, exact Git-format SHA-1 object validation, raw invalid-UTF-8 paths, worktree observation, staged R100, ordered PR parents and true divergence. The same-host sample fell from 65.46 pytest seconds with 3,333 direct and 70 descendant Git starts to a 1.96-second median and zero Git or Python-audited process attempts. Comparable local TIA coverage fell by 23 lines and 10 arcs, all inside the native Git pipe runner. Other existing snapshot tests still exercise the pipe runner. [Local evidence](https://github.com/kburson/aitm/blob/457eb803d3155305c5cef9a9f78faf08c3cae08d/.aitm/stories/006/627/retro/2026-12-02-627-tia-selection-local.md)

Exact draft f2b8f5917c2a38b9f989fadfa9b133223b53ae0c against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge e7e52166e6a89764527971d5aaa01be0335df23c and tree 5e706b89b0fa50eb807db077d0bb08bf11477f23. All four hosted workflows, independent exact Grok 4.7 source acceptance and the trusted exact-base verifier passed. Hosted Core is 1,494 unit and 16 integration, and Usage is 1,654 unit and 132 integration. [Repository CI](https://github.com/kburson/aitm/actions/runs/46825803281) · [Core CI](https://github.com/kburson/aitm/actions/runs/46825803354) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46825803400) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46825803340)

#627 stays Dev and #628 stays draft while C71 and other repository-tooling tests still launch installed Git. This qualification covers the TIA selection batch only.

- [Hosted readback](../attachments/2026-12-02-627-tia-selection-qualification/tia-selection-hosted.json)
- [Independent exact source review](../attachments/2026-12-02-627-tia-selection-qualification/tia-selection-source-review.json)
- [Trusted verifier](../attachments/2026-12-02-627-tia-selection-qualification/tia-selection-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-02-627-tia-selection-qualification/tia-selection-engagement.json)
