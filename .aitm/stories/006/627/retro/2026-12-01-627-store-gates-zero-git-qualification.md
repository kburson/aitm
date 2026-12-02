# C05 and C06 exact store adapter and ref gate qualification

The replacement keeps the real Python Git adapter, backend transaction, binary writes and receipts, CAS races, durable retry, exact validator and checkout fencing. It supplies ordered Git responses at the process boundary and retains real advisory file locking. Three replacement samples recorded zero Git starts and zero audited process attempts, with a 0.39-second median. The legacy 29 cases took 25.58 seconds with 1,554 direct plus 43 descendant starts. Fresh comparable Core unit-only coverage gained 19 lines and 17 branches. [Local evidence](https://github.com/kburson/aitm/blob/8baf96b3d4f0e67709eeb4f4317ac859bec3878b/.aitm/stories/006/627/retro/2026-12-01-627-store-gates-local.md)

Exact head 05687d139cdd1a40593d005f818ef0960e6f20c2 against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge 31eda03aee8358128dee4750b821548b9c17e267 and tree c3b0018d109ac11a45590366a029b6226a12e2c2. Exact required CI, Windows wheel, effort portability, independent source review, and trusted exact-base verifier passed. Hosted Core counted 1,485 unit and 25 integration cases, 1.66% integration. Usage counted 1,647 unit and 139 integration, 7.78%. Both hosted unit floors and strict integration caps passed. [Repository CI](https://github.com/kburson/aitm/actions/runs/46818761408) · [Core CI](https://github.com/kburson/aitm/actions/runs/46818761290) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46818761318) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46818761279)

The exact legacy C12 hook chain still measured 840 direct and 29 descendant starts in 16.39 seconds. #627 stays in Dev and #628 stays draft pending the full-suite budget.

- [Hosted readback](../attachments/2026-12-01-627-store-gates-qualification/store-gates-hosted.json)
- [Independent exact source review](../attachments/2026-12-01-627-store-gates-qualification/store-gates-source-review.json)
- [Trusted verifier](../attachments/2026-12-01-627-store-gates-qualification/store-gates-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-01-627-store-gates-qualification/store-gates-engagement.json)
