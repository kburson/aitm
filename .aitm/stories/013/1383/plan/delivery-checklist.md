# #1383 · Delivery checklist

- Local qualification passed. Owner approved exact hosted candidate and recovery tests. Native admission clear. Parent #1171 Dev, #1382 delivered. Codex owns delivery and closure.
- [Hosted plan](hosted.md) and [independent JIT](reviews/hosted.md) accepted. Hosted Dev on codex/1383-hosted-refresh from trunk 118cad228effe9f9032fa0b718f040904a4d83ec. No later story included.
- Test · [PR #1391](https://github.com/kburson/aitm/pull/1391) head 397a01831eddb390db36da8f3df65dc94dac6455 and tree 654284060c0fdfba481b834f01d721fe153552cf verified against declared trunk. Four new isolated unit tests failed before implementation and passed after. No new integration suite tests. Dashboard 185 passed plus 134 subtests. Workflow lint and local four-mode rehearsal passed.
- [First file check](https://github.com/kburson/aitm/actions/runs/50829565438/job/156872972560) failed for 397a01831 on the checkout comparison and coverage API call. Return to Dev. Use checkout action output and add the single required exact runner inventory record for the already planned read-only authentication check. No guard or permissions change.
- Replacement Test · clean head c8168d2dd875ae60b2e782ce43761c4719e3d886 tree c6f909c7d61f28e0c207cd2ecd7d309859bf493c verified on GitHub against the unchanged declared base. Full file checks, exact external call guard and workflow lint passed locally.
- In review · [Authenticated CI and trusted verification](release-ci.md) passed for the PR candidate. Independent SAR and XPR required before merge.
- [SAR and XPR](reviews/hosted-code.md) accepted the verified candidate. Integrated verification and hosted tests remain.
- PR #1391 merged at bc93a0a49abf788d5f02114f2c3ce574b227bdcc. Both parents and the reviewed tree matched. Installed rehearsal passed on the integrated code for A, B, synthetic and coverage only with 483 coverage files. Remain in review for live qualification.
- Returned to Dev and Planning · automatic A passed on 50836057974. Invalid dispatch 50836674057 and valid dispatch 50836786833 both stopped before upload. Empty environment value on manual path invalidates the negative control. Repeat all drills after correction.
Independent Grok 4.7 accepted [direct binding amendment](direct.md) round 6, SHA-256 dae9ef8ec497ebcd4ea0873f4da1ba71d66c95fe008ce7eb12d314e10a524a7a. No material findings.
- [Correction PR #1393](https://github.com/kburson/aitm/pull/1393) · Test on bda38bf3a0daab1125b8521e4740b2c1b34efebb. Red then green direct binding and deployment parity. Applied the existing queue-only actionlint exception to the manual workflow. Lint, guard, 185 tests with 134 subtests and all four installed modes passed.
- In review · [Authenticated CI and trusted verification](direct-ci.md) passed for the PR candidate. Independent SAR and XPR required before merge.
- [SAR and XPR](reviews/direct-code.md) accepted the verified candidate. Integrated verification and hosted tests remain.
- #1393 merged as 88a685b58fd2683e1209152c3b91e99355364986. Verified parents, tree and integrated four-mode rehearsal. Restart hosted qualification from automatic A.
- Fresh automatic A 50841393255, wrong-generation rejection 50842010175, confirmed hold cancellation 50842154187 and manual A recovery 50842307613 passed. Exact 483-file coverage and authorized Viewer A preserved. Withdrawal and new release pending.
- [Signed hosted qualification](../retro/hosted.md) passed. Approved B is live. Recorded transient prior bytes, verified withdrawal, stale replay denial and repeated readback.
- Done · #1383 closed completed, Delivered, linked #1391 and #1393, Actual coverage partial. Stop here.
