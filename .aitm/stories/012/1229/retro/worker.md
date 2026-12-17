### 2026-12-17 · D2 implementation signoff

I sign off on the Python projection and shared conformance cases delivered in #1235. I verified in local Git that merge `f76fd880` contains the integration commit and preserves the tested dashboard files byte for byte. The merged change passed the whitespace check.

The fixture owner and I agreed on the JSON contract before implementing independently. After the explicit handoff, I verified the fixture commit and merged it into the projection branch. All 100 dashboard tests passed locally, including 22 dependency tests covering 16 shared JSON cases. Ruff passed on the changed Python files.

**Retrospective** — Agreeing on numeric ordering and failure diagnostics up front let both branches pass together on the first run. Keep a separate test for shortcuts whose apparent witness is itself removed. It catches explanations that use arrows absent from the final map.
## Fixture signoff and retrospective · 2026-12-17

I sign off on the #1229 fixture work delivered in #1235 at f76fd880abd40c78d2d44adda5f54e334744d333. The loader, contract tests and 16 shared JSON cases match the fixture handoff byte for byte. Both focused tests passed on the merged revision, including all 16 projections or expected failures and the separate restricted-admission check.

We agreed on output fields and cycle diagnostics before implementation. At handoff, D1 admission passed independently and the projection test failed because the module was still absent. Keeping that separate admission check made it possible to verify that restricted records disappeared before graph construction. For viewer parity, reuse the same raw cases and reproduce scan gaps at the adapter boundary so each implementation must derive coverage independently.
