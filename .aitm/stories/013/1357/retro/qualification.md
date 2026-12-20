# #1357 · Private build and installed reads

[Owner-approved plan](https://github.com/kburson/aitm/blob/969e5548f47719b40cfb3376c0061de2074c03d9/.aitm/stories/013/1356/plan/implementation.md) · [PR #1364](https://github.com/kburson/aitm/pull/1364)

**Installed observation passed** on candidate b31fc19bfbc4eb8121d34b6a58ff51212df3f4ce, tree 0a93ed6cb9e457bcc585472650f733167728c58c, from trunk f4c112179b6a5473460eebf70ea1cb101ddcd45f and planning c744f3d84618bf1c4e4587ba0fa108bc586ed4f0. This proves local advisory reads. No migration, native store, new credential, production activation or #1239 export was authorized or performed.

## Private verification

- Six private wheel digests and the locked requirements digest matched the build manifest. Manifest SHA-256 77b0b4d8ab4d7ba331054a9a8367923dd515a91319b15971f929604ea97c078e. The isolated interpreter, launcher, module locations and Core and GitHub Python files matched their pins. The reader checked the project UUID, origin, refs, candidate ancestry, tree and cleanliness before and after observing.
- Two fresh processes outside the checkout used the pinned interpreter with isolated mode. Their observations and argument traces were byte-identical, SHA-256 5860ee91b7f1c2cf30bb8fad42ef8ab0a22dab7b977d96892b334880762b2d56. Each issued 15 fixed GET invocations through GitHub CLI 2.97.0. Authenticated actor twice, repository once, Project 24 three times, issues and parent membership four times, dependency lists three times and heads twice.
- Confirmed open #1239 under #1 and blocking #1240 in both directions. No incoming blocker. Six planning files still matched the earlier research hashes. Acceptance matched. Board Backlog, P3, M, rank 330 and 3.75 estimate. Issue prose still shows 140.6. No reconciliation or historical acknowledgement.
- An empty login home returned unavailable. Four write methods reached no transport double. Negative tests also exercised in-flight denials, deadlines, account changes, partial pages and missing authority. Refs, checkout status, anchor absence and CLI configuration sizes and timestamps were stable. The reader never requested or retained a token. The trusted account remains write-capable. This is an application-level argument trace, without wire inspection or credential-store audit.
- The baseline had 4,970 passing Core units. The final implementation passed 4,991 Core units, 178 installed provider tests, lint, format and targeted type checks. Source-only loading lacked provider metadata. Installed tests restored the extension entry point. The initial file check identified four new local reads. Four exact call-site fingerprints were registered and rechecked. The pinned legacy provider lane remains intact. New input tests use candidate Core.

## Independent source disposition

Grok 4.7 reviewed the source in fresh standalone sessions. Both SAR and XPR accepted on each revision. The final review covered the four-site inventory delta and the installed proof. No blocking findings. Receipts are private, with hashes below. Delivery remains subject to hosted CI, trusted verification and exact integration.

- 5425485af · 3c4b8b259fdf0f8aac5364caec014678c628ec63d8c1b87a77e4318ac8eb25c4
- b31fc19bf · a32c11cc691168f5cca974f84ff6e6044a63b448932d52440346cf7f5badac9a

## Integration and signoff

**Delivered** in [PR #1364](https://github.com/kburson/aitm/pull/1364) at [trunk 0ce4be86f](https://github.com/kburson/aitm/commit/0ce4be86f88449e423ba117299ffe7e248e77977). The two merge parents were the reviewed base and candidate. The integrated tree matches both the reviewed and authenticated test tree. [PR checks](checks.json) show 29 passes and five skips. [Trusted verification](verified.json) passed. [All six push workflows](trunk-jobs.json) passed. The merged PR was linked to the original #1357 before manual close.

A separate rebuild on the merge commit reproduced all six candidate wheel digests. Integrated private manifest SHA-256 265fc1ad81512fcff84e669046fd1c77f94df14893464f2e399dbd9fb6520d59. Two new isolated processes against trunk 0ce4be86f88449e423ba117299ffe7e248e77977 and planning 872d57ded61b3cd6a1c07a61e949c740974aeb32 returned identical 15-GET traces and observations, SHA-256 78194d81033a2f88d39f0c22412a7f0f4c3c856b6c7bf11c8534cc8e99375242. Compared with the reviewed candidate, only the two Git heads changed. Missing login was refused. Readbacks of refs, status, configuration metadata and anchors matched. No production activation or changes to #1239, its history or its dependencies.

Recorded 0.4478 elapsed hours from Dev at 2026-12-20T05:07:16Z to signoff at 2026-12-20T05:34:08Z. Partial status reconstruction includes waits. [Agent cost](agent-cost.md) is incomplete. #1356 stays open. #1358–#1362 remain in Backlog pending owner direction.
