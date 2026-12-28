**REVISE** #1470 design round 1. Reviewed SHA256 `fe53c971dffcdc6a40af161dbb582e282901e93307298a146e02146186bd190e`.

The target honestly separates description repair from the missing delivery target and from preparation. Graduation records issue, parent, and kind only, so there is no formal plan key. Rank 30 and identical section text prove scope text only. The migrated parent has no accepted plan; the installed check is TargetUnavailable ("The exact accepted parent plan is unavailable"). Plan checks already passed. Prepare-binding and binding-ready stay unknown (`transition-preparation-required`, `qualified-provider-unavailable`); promotion stopped at `qualified-transition-preparation-unavailable`. The copy rebind (source `869f7d99…:624a8034…`, unchanged body `786c68fe…`, tip `2d31aa6c…`) is history to record. This is not closure of #1458.

**F1.** Scope names two sources. Only parent #1455 plan section 30 is proven: child verbatim, 1568 bytes, digest `e3efb665116be2f3fd019dbc8782c53bb1da76a8e1aa26bb56d00b9b3580eba0`. Plan body `786c68fe…` and plan digests `c9256362…` / `105c465a…` differ and stay untouched, including review `review-1458-bb7fd6c4…` and identity `d49cbc76…`. The `## Scope` body must be exactly those bytes. Record section 30 and the digest beside the repair. The parser ends Scope at the next `##`, so the body must exclude `## Tracking correction` and later history.

**F2.** A complete description is unproven. The parser emits one only if exact `As` / `I want` / `So that` lines survive details-stripping and the H1 strip. This record does not show those lines inside digest `e3efb665…`. If they are already in those bytes, copy them unchanged. If they are absent, leave the native description absent and leave that criterion open. Composing a statement to force a parse is outside this repair.

No other findings. #1458 stays paused. Legacy migration input only. No store hand-edit, target guess, fixture transplant, or issuance rewrite.

1470