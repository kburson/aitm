# C10 and C18 exact repair and snapshot readback qualification

C10 keeps the separately seeded local and shared parent chains, exact unpublished recovery ref, one forward repair with retry, forgery rejection and cold validation. C18 retains real SQLite WAL, locked and corrupt fallbacks, cached installed reads without transport, and explicit refresh with an independently retained local writer. Three replacements recorded zero Git and audited process starts at a 0.42-second median. The legacy pair of modules took 58.51 seconds with 3,090 direct and 244 descendant starts across three cases. Git-exec denial passed. Fresh comparable Core unit coverage gained 209 lines and 18 branches. [Exact plan and local evidence](https://github.com/kburson/aitm/blob/1e95068fbecc66412681ed29671d7f51b13f3da3/.aitm/stories/006/627/retro/2026-12-01-627-history-local.md)

Exact head 872bcf538fd15d747d10a4e4de42b0a08f47964d against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge f81db11fd175ffe78e8f2d89d16142e5d292da20 and tree 266351e7d8d3b4779ed73d6e79750613fb57c829. Both hosted workflows, independent exact source review and the trusted verifier from the exact base passed. Hosted Core counted 1,445 unit and 65 integration cases, 4.30% integration. Usage counted 1,644 unit and 142 integration, 7.95% integration. Both unit floors and strict integration caps passed. [Repository CI](https://github.com/kburson/aitm/actions/runs/46812292916) · [Core CI](https://github.com/kburson/aitm/actions/runs/46812292920)

The fresh C14/C63 legacy pair still recorded 2,047 direct and 35 descendant Git starts in 33.34 seconds. The full-suite limit remains open. #627 stays in Dev and #628 stays draft.

- [Hosted readback](../attachments/2026-12-01-627-history-qualification/history-hosted.json)
- [Exact source review](../attachments/2026-12-01-627-history-qualification/history-source-review.json)
- [Trusted verifier](../attachments/2026-12-01-627-history-qualification/history-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-01-627-history-qualification/history-engagement.json)
