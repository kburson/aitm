# #1402 · Provider engineering sign-off

Codex · implementer · December 23, 2026 UTC · partial delivery only

[PR #1426](https://github.com/kburson/aitm/pull/1426) landed at [c85b47b69](https://github.com/kburson/aitm/commit/c85b47b699c6de4e753e0f6f7f420414354410d9) at 15:53:25 UTC by ordinary manual merge. The ordered parents were trunk a7a36e665115d80e68dc55574b640b8309a936b9 and head 1c4021651429ba83976ea354cf08ea0860cede66. Remote Git, local Git and the GitHub API agreed. Tree 5435a791625096f1bd0efc5650f9c0d187089312 matches the tested preview and [both independent approvals](../plan/review-1426.md). No bypass, auto-merge or AITM PR mutation.

After readiness I authenticated the same 29 passing jobs and five skips against the same head, base, workflow attempts and issuer. The [pinned verifier](../plan/ready-1426.json) confirmed the draft subject. Trunk required the strict integration and coverage check from GitHub Actions and permitted merge commits with zero required native approvals. No native reviews or pending requests. [Post-merge provider job](https://github.com/kburson/aitm/actions/runs/51374396185) passed.

I rebuilt Core and GitHub from an archive of the exact merge. Both wheels matched the [recorded hashes](../plan/delivery-checklist.md) byte for byte. All 310 installed package files matched. Dependency checks and 482 tests passed offline. With the landed provider and temporary state, two authenticated observations recognized ruleset 26821812 at planning 435529311b84d07777ffaaaa93d03f3af9b5663c. Observation digest 63a7fdd64dc8e9ee63d6e635f9a951bdb0f1f4075324d53f18312726e9648a4d. Repeat on every decision. Hooks, provider and doctor setup remain pending.

**Delivered with high confidence for the [approved provider plan](../plan/planning-protection.md).** Explicit injection worked without changing Core, the default CLI or automation. Private host eligibility remains unresolved. No pilot writes, cutover, closure or later-story authority. The first CI failure remains unexplained.

**Coordination correction.** I missed the closing reference on the PR. GitHub closed #1402 at 15:53:26. I reopened it at 15:54:05 and restored Dev after the project selected Ready for Planning. The native #1260 link remained intact. [Board reconciliation](https://github.com/kburson/aitm/actions/runs/51374540970) restored the derived blocker list byte for byte. Verified #1 Dev, #1402 Dev 349, #1260 Planning 350 and #1176 Refine 510 with the three offline children Done. Check closingIssuesReferences explicitly before future partial merges even when the PR states that the story stays open.

## Partial Actual and Agent Cost

Observed 15:27–15:55 UTC including CI, review waits and correction. Exact effort and billed costs unknown. [Preliminary accounting](../plan/delivery-checklist.md) and [final accounting](../plan/review-1426.md) included once below.

| Activity | Cached input | New input including cache writes | Output | List USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Claude rounds 6–8 | 3839 | 55122 | 8098 | 0.6036798 | Unknown |
| Claude rounds 9–10 | 5082 | 48677 | 8808 | 0.5665764 | Unknown |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Known review subtotal | 8921 | 103799 | 16906 | 1.1702562 | Unknown |

Signed by Codex for the provider engineering change only. Parent acceptance remains open.
