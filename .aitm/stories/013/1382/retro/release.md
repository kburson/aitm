# #1382 · Release retrospective and sign-off

Codex, implementing and closure owner · attempt 2 · 2026-12-21T08:53:05Z. Delivered, high confidence. The owner approved the exact release, existing anonymous Pages origin and rollback after the [provider checkpoint](provider.md). The [release plan](../plan/release.md), independent [plan](../plan/reviews/release.md) and [code](../plan/reviews/release-code.md) reviews and [verified CI](../plan/release-ci.md) match the delivered scope.

## Delivery

[PR #1390](https://github.com/kburson/aitm/pull/1390) landed by ordinary merge at 2026-12-21T08:45:26Z as [118cad228effe9f9032fa0b718f040904a4d83ec](https://github.com/kburson/aitm/commit/118cad228effe9f9032fa0b718f040904a4d83ec). Remote trunk verified both parents 798128af5100890c373c39e6495a03439369ceeb and 9f240b1069e6dbcd430158c2f72aa12ee4dc246b, reviewed tree 406085d6d14d9d1ddb930f83602ae4b56b1da69f. Rebuilt both modes on the integrated source. No native selector affected. Native admission was clear.

- [viewer.yml](https://github.com/kburson/aitm/actions/runs/50763023167) passed.
- [tia.yml](https://github.com/kburson/aitm/actions/runs/50763023063) passed.
- [github-provider.yml](https://github.com/kburson/aitm/actions/runs/50763023234) passed.
- [agent-cost.yml](https://github.com/kburson/aitm/actions/runs/50763023180) passed.
- [history.yml](https://github.com/kburson/aitm/actions/runs/50763023049) passed.
- [ci.yml](https://github.com/kburson/aitm/actions/runs/50763023140) passed.

## Hosted verification

- [Combined Pages run](https://github.com/kburson/aitm/actions/runs/50763702592) · deployment 8721816033 · authenticated artifact 17421363622 · `sha256:86b4d3829147ac3845cb02b6c5252419d777e748ef6a1921e4070d271535e97a`.
- 2026-12-21T08:52:52Z · anonymous [Viewer](https://kburson.github.io/aitm/viewer/) and [manifest](https://kburson.github.io/aitm/viewer/manifest.json) matched approved SHA-256 `6f8ca8b80918c186c9bfeebc31622d8dda6d665c9339ec6b9785976e961140cd`. Five Viewer files, all 483 coverage files preserved byte for byte from the separate report. No extra entries or payload in deployment logs.
- Public HTTPS, unchanged trunk-only environment, no custom domain. Verified direct origin and digest routes, 12 absent alternate paths, exact issue links, keyboard focus, narrow fit, clock boundary and no offsite requests in Chrome. Rechecked approved source, private installation and local fallback. No other records or maps included.
- Rollback rehearsed locally using the pinned synthetic fixture with fresh coverage. Retain the exact approved input for future coverage builds. No automatic change to snapshot or cutoff. Public copies may persist.

## Lessons and ownership

The reviewed pin and isolated staging kept real data out of Git and the separate archive. Package mirror failure and an unrelated inventory test delayed CI. A partial rerun failed artifact custody. Prefer a complete CI rerun for coupled evidence. The release is a historical snapshot and becomes stale after 24 hours. Changed snapshots and fault recovery remain with #1383. Maps remain with #1241. No subsequent pickup.

Manual delivery timing is partial. Implementation hours and billed cost unknown. [Story activity and cost](../story.md#agent-cost).
