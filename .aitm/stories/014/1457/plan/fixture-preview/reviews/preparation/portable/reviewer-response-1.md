---
story: 1457
level: "xpr"
artifact_path: ".aitm/stories/014/1457/plan/fixture-preview/preparation.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "preparation"
submitted_at: "2026-12-26T07:19:33Z"
artifact_digest: "sha256:014f14955b839d0907fa7973b35afc858d10b87e5f633abfd6cdc33d647de883"
finding_ids: ["F1", "F2", "F3", "F4"]
---
## Decision

revisions-requested

## Original response

**REVISE**

SHA256 `014f14955b839d0907fa7973b35afc858d10b87e5f633abfd6cdc33d647de883`

Fixture-only scope, unchanged story and plan bytes, denied network, preserved product tree, and local-only credit match the commission. The cache-hit path in the supplied `provision` is the right cold-cache reading. Four corrections are required before continuation.

**F1. Budget.** Step 6 charges 181 minutes and allows 395 more. The sum is 576. A ten-hour cap leaves 419. Name one remainder: cap minus minutes already charged. Fold the 24-minute gap into that figure.

**F2. Refusal record.** The `aitm.command-result/v1` for operation `2131146ac1a8499b8e7db3f0aeb2e8f9` stops inside `preparation-unavailable: The exact locked envi`. Close that object, or mark the excerpt and quote the full `ProvisionUnavailable` sentence from the supplied `provision`. State that preparer, environment, inventory, and result digests are still undemonstrated.

**F3. Prewarm binding.** Publish the sealed environment with Core’s own receipt publication for this installation: a new runtime directory, the same identity before and after, and no overwrite of an existing receipt. The installed `test prepare --offline` in the deny-default sandbox must read that same cache. Keep the prewarm out of a nested sandbox. Step 1 already records that a nested sandbox cannot initialize. `provision(offline=True)` then has to return ready from that cache.

**F4. Ancestry pin.** Replay stays blocked until planning `c4af4c998fbcbf12b694d7845e07b543313f7a26` is shown to be a direct child of the full parent now written only as `245918f28`, with a diff limited to #1457 evidence.

Standing limits: private dependency-free fixture metadata, simulation without hosted CI or PR credit, and a recorded hold when a mandatory proof is absent.

1457