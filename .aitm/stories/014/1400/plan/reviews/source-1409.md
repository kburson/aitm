# #1400 · Independent source review

[PR #1409](https://github.com/kburson/aitm/pull/1409) · [Plan](../2026-12-22-1400-restart.md) · [Installed checks](../installed-1409.md) · [Trusted verifier](../verified-1409.json)

Off-platform Grok 4.7 after primary authority unavailable. No native approval submitted. One successful model call and turn. Exact accepted plan, CI summary, trial report and patch verified. Receipt SHA-256 72046d96f9074d81ec774641322c9280a3954985084af13481588a41ab145734. No activation grant.

SAR: ACCEPT
XPR: ACCEPT

2026-12-22 UTC. Head `9d0356bf41b55fa69f6790f78a8c4f3553505d09`. Tree `2a2797b8f107dd5f69454a21f7a7f2b8de6052ad`. Base `58655ed3bdb9499cfa3958d0132235abc8853944`. Bundle `40b7e453760a7f1e80f25e533d78411c63564726521c50095c85f7845544cb08`.

No material findings. The draft keeps recovery inside Core: the original operation record supplies `project-backlog:<operation>`, the resume path does not send, and a missing reader leaves that obligation in place. Clearing it requires a typed grant bound to routing, repository, namespace, issue, source, both operation IDs, marker origin, policy, workflow, initial state and action, plus an authenticated receipt, a complete live observation at the same revision, active unexpired authority, and a recheck that policy and snapshot are unchanged. Malformed or mismatched reader results, including expiry, revocation, lost receipt, forged acknowledgement, drift, foreign targets and incomplete reads, retain the action. A missing publication conflicts. Other issuers, local projection rules, and Host and Projector refusals stay as they were. The default remains an empty read port, with the private coordinator outside the tree.

Unit coverage exercises parent and child, a later child publication, original marker revisions across two restarts, send counts, the workflow-only fence, a concurrent tip move, and the listed proof failures. The reported Core run `51113265619` and authenticated run `51113265669` passed on this candidate. The installed trial matches the approved defect scope: unrelated same-actor write and receipt loss stayed pending with one claim, durable receipts cleared on two cold reads with the original publication and no extra send, and a later away-and-back status edit invalidated that receipt.
