# Shared-store schedule fixture qualification

The retained concurrent test still exercises both workers, the four fault boundaries, a lost acknowledgement after remote acceptance, and typed readback from the worker whose checkout has yet to fetch. Its isolated repository fixture preserves exact push lease arguments and caller scratch cleanup. The matched test moved from 50 direct and 23 descendant Git starts in 2.38 seconds to zero Git and audited process starts in three runs, with a 0.16-second median. Unit-only Core coverage stayed at 15,634 of 18,178 lines and 4,217 of 5,888 branches. [Local evidence](https://github.com/kburson/aitm/blob/e329a48543e63b13d6756825fb72a3417e2147f1/.aitm/stories/006/627/retro/2026-12-02-627-shared-fixture-local.md)

Exact head e4e71d339df831a6c204e770b4670055f6a005d6 against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge 1094bf376edb4fb79032fdc88bb6d58047793977 and tree 2e6190b04fcab8aaebcd6a464b548f7fab374d66. The independent exact source review, trusted verifier and all four hosted lanes passed. Hosted Core has 1,494 unit and 16 integration cases (1.06% integration). Usage has 1,647 unit and 139 integration (7.78%). [Repository CI](https://github.com/kburson/aitm/actions/runs/46822320719) · [Core CI](https://github.com/kburson/aitm/actions/runs/46822320756) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46822320676) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46822320733)

A fresh macOS Core sweep on this head covered 1,510 cases across unit, common integration, loopback and native groups. 1,509 passed and the Linux-only case was skipped. Core emitted 1,148 direct and 77 descendant Git starts, all attributed to test nodes. C71 accounts for 1,215. The genuine C08 and C24 adapter cases account for eight and two respectively. No Git starts were recorded in Core unit, loopback or native groups. Coverage was disabled. This is a Core-only snapshot and #627 remains Dev with #628 draft.

- [Hosted readback](../attachments/2026-12-02-627-shared-fixture-qualification/shared-fixture-hosted.json)
- [Independent exact source review](../attachments/2026-12-02-627-shared-fixture-qualification/shared-fixture-source-review.json)
- [Trusted verifier](../attachments/2026-12-02-627-shared-fixture-qualification/shared-fixture-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-02-627-shared-fixture-qualification/shared-fixture-engagement.json)
- [Mac Core sweep case, phase and Git evidence](../attachments/2026-12-02-627-shared-fixture-qualification/core-sweep)
