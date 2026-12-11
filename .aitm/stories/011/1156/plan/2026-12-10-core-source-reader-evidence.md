# #1156 Installed Core reader evidence

- The installed reader found pickup, Core's accepted assignment, and Done in the disposable leaf workflow's committed journal. It matched the original close operation, complete native close batch, retrospective digest, and previously published delivery proof at `f5179295fb647a67efb4abce774f82cefd14c341`.
- The verified Dev checkpoint had no terminal receipt. An unrelated Git commit was refused. Backlog and Ready for Planning were missing from the Done fixture and were reported explicitly.
- An incomplete original operation, a retrospective absent at Done, and a proof absent before Done all withheld terminal authority. Separate snapshot controls withheld it for an absent or altered close receipt and absent delivery proof. A late typed session following a legacy attempt did not acquire assignment coverage.
- An independent local source re-review passed the two hardening changes on `3666d3b1657ea94c16fed2a619ded7d0a00dad10` against `1f54df04ccc904e791ebb4ecb2526e9096c66d86`. The same code passed all 4,247 Core unit tests.
- A second installed fixture used the normal Core workflow to publish Backlog, Ready for Planning, and Dev. The reader reached each checkpoint through verified shared history and returned the exact event and operation IDs and timestamps. It reported each later boundary as absent until it had occurred. This fixture did not include Done.

The Done fixture has no enrolled native provider and remains externally unverified. Production Actual remains on Hold. Registration, authenticated provider import, and a qualified end-to-end installed pilot are pending.

[Reader pull request](https://github.com/kburson/aitm/pull/1157) · [Machine-readable evidence](2026-12-10-core-source-reader-evidence.json) · [Grok plan acceptance](reviews/2026-12-10-grok-4.7-plan-pass.md).
