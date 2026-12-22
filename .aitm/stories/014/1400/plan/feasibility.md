# #1400 · Controlled feasibility · 2026-12-22 UTC

Codex · Baseline trunk 58655ed3bdb9499cfa3958d0132235abc8853944. Owner authorized a fresh private test repository and dedicated private Project. Trial with owner UI repository cleanup by exact list. Operator verifies and removes the dedicated Project. No production changes. Distinct private credentials and identifiers are excluded from this record.

## Live receipt controls

With a unique private repository and Project, pin the actor, immutable repository, issue, Project, item, field and option IDs. Verify a separate prior option. Before each send take a durable SQLite claim keyed by a digest of target and operation. Require a correlated GraphQL mutation acknowledgement, matching item and fresh status read with one new transition from the expected prior state by the operator. Commit receipt before returning to the consumer. Test fresh processes against the same claims.

- Unrelated operation with identical actor and destination wrote Backlog. The claimed operation had no correlated receipt. Pending after restart. Duplicate refused.
- Exit 77 after the host accepted the mutation, before journal commit. Backlog persisted. Pending on restart. Duplicate refused.
- First positive attempt read Backlog before its timeline had caught up and refused. Its claim remained unresolved. Later timeline visibility alone did not repair the missing acknowledgement.
- On a new issue allow up to six one-second readback observations without resending. Require the unchanged event prefix and a single matching addition. Exit 78 after durable commit, before returning to the caller. Two fresh observers reported verified. Duplicate refused. External edit to In Progress and then back to Backlog both gave pending, including the identical final field value.
- Four unique claims, one acknowledged. Private journal SHA-256 bf59b618ccd81f4b9b2cb9266738ff6cd155f788c6d864bfc24996d681324aa5. Initial probe c9c77a1189d5d4f8954fca8f09c11e36a8a263d64e999094494652027bd4c3b5. Bounded probe 619a76d1ad05791fd7213fea46e13e0931a2ebf61546295f94abfa95283e6d42.

## Installed baseline

Offline wheel 6f8e69f2b80e0991c2250818f1691fe6af7304c11bbdb8affa87f634b85a17e4 outside checkout. Fresh local code default and shared file-only planning remote. Committed GitHub issuer with fixture namespace and two synthetic drafts. Injected identity provider restricted to preassigned issue identities for these drafts. Initial cli.stories.handle calls completed and verified publication with project-backlog pending on both parent and child. Two fresh process resumes after the child commit returned empty pending and verified retained graduation, despite both unacknowledged actions. The installed baseline has no coordinator read port. Probe hashes 2f7b44c12be91b433010dad73c02017111b9a5360ca719d9c977a35ae9b80389 and 8b7d2b07dadf0f40be9f93abc76e4d8380c6b8d6eb0fc4156b3339d6e0f9fa27.

Init reported pending host protection, hooks, doctor and provider. These tests exercise an installed injected interface only. Do not use this fixture for live activation. Coordinator and Core were separate experiments. Product acceptance must join them on fresh bindings, include the original publication and policy, and repeat both negative cases and the durable positive case against the candidate.
