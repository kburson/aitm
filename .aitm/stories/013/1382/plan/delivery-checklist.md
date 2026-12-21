# #1382 · Manual delivery checklist

Codex owns delivery and closure. Attempt 1 for the read-only binding under #1171. The owner approved the private selection and allowlist. Publication still requires an explicit decision after local verification. Keep #1382 open.

- Planning passed [independent review](reviews/provider.md). Follow [provider scope and gates](provider.md) and the [manual checklist](../../../../manual-delivery-checklist.md).
- Dev on codex/1382-read-only-links into trunk at f81c867bb5bcc8891c7c52d972a5b1b536c7fd7a. Native admission passed. Dependencies #258 and #524 closed. Private baseline installation passed 189 provider tests. No changes to hosting or the historical installation.
- Test · [PR #1389](https://github.com/kburson/aitm/pull/1389) verified clean head 8390a00e8ed01c6db09307f00943cc4dc56dbf67 tree c41e7f70cb913d49bd041fd247e0915a10a9537d against the declared trunk base. Baseline failed to import the new function. Installed wheel passed all 227 provider tests including 38 isolated new cases. No new integration tests. Lint and the 16-case dependency baseline passed.
- In review · [Authenticated CI and trusted verification](provider-ci.md) passed for the PR candidate. Independent SAR and XPR required before merge.
- [Off-platform provider review](reviews/provider-code.md) accepted on the verified head. Native admission clear.
- [Provider merge and local sign-off](../retro/provider.md) verified. Hold publication and final acceptance for the owner decision.

## Release attempt 2

- Owner approved the exact local release for GitHub Pages and rollback. Codex owns delivery and closure. [Plan](release.md) and [release review](reviews/release.md). Native admission clear. Original prerequisites remain satisfied. Dev on codex/1382-publish-viewer into trunk at 798128af5100890c373c39e6495a03439369ceeb.
- Test · [PR #1390](https://github.com/kburson/aitm/pull/1390) verified against declared base with clean head 9f240b1069e6dbcd430158c2f72aa12ee4dc246b and tree 406085d6d14d9d1ddb930f83602ae4b56b1da69f. Import failed before implementation. Five new isolated unit cases, no new integration tests. Dashboard 181 passed and 134 subtests passed. Workflow lint and both release rehearsals passed.
- In review · [Authenticated CI and trusted verification](release-ci.md) passed for the PR candidate. Independent SAR and XPR required before merge.
- [Independent release SAR and XPR](reviews/release-code.md) accepted the exact verified change. No native review required.
- [Hosted verification and signed delivery](../retro/release.md) passed. Close and verify both PR links, disposition and partial actual coverage.
- GitHub closed completed 2026-12-21T08:53:19Z. Project 24 confirmed Done, Delivered, partial actual coverage and native PR links #1389 and #1390. Planning Done 2026-12-21T08:54:45Z. #1383 remains Backlog with its closed prerequisite retained and active blocker projection cleared. #1171 stays Dev. No new pickup.
