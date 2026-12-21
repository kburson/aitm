# #1383 · Delivery checklist

- Local qualification passed. Owner approved exact hosted candidate and recovery tests. Native admission clear. Parent #1171 Dev, #1382 delivered. Codex owns delivery and closure.
- [Hosted plan](hosted.md) and [independent JIT](reviews/hosted.md) accepted. Hosted Dev on codex/1383-hosted-refresh from trunk 118cad228effe9f9032fa0b718f040904a4d83ec. No later story included.
- Test · [PR #1391](https://github.com/kburson/aitm/pull/1391) head 397a01831eddb390db36da8f3df65dc94dac6455 and tree 654284060c0fdfba481b834f01d721fe153552cf verified against declared trunk. Four new isolated unit tests failed before implementation and passed after. No new integration suite tests. Dashboard 185 passed plus 134 subtests. Workflow lint and local four-mode rehearsal passed.
- [First file check](https://github.com/kburson/aitm/actions/runs/50829565438/job/156872972560) failed for 397a01831 on the checkout comparison and coverage API call. Return to Dev. Use checkout action output and add the single required exact runner inventory record for the already planned read-only authentication check. No guard or permissions change.
