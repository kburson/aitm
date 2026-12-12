# #1141 native epic pilot with two independently closed children

**Passed.** The disposable installed Core project enrolled the parent and both children before pickup. Core pinned each child to its own literal delivery target before validation, then admitted distinct hosted attestations, independent source reviews, signed native closes, and separate producer checkpoints. Readback of the exact parent qualification reproduced the measured result.

| Contribution | Actual, milliseconds |
| --- | ---: |
| Child 2 | 1,359,741 |
| Child 3 | 1,330,373 |
| Parent orchestration | 61 |
| Epic total | 2,690,175 |

The recovered Codex unblock used the exact durable native endpoint timestamp. A second process replayed the same receipt and found one native response. See the [Codex endpoint receipts](2026-12-12-1141-independent-pilot-endpoint-receipt.json) and [same-enrollment native events and Close receipts](2026-12-12-1141-independent-native-epic-pilot.json).

Core correctly held the first run when one child advanced a shared target that the other child had pinned. The [first-run receipts](2026-12-12-1141-native-epic-first-run.md) remain in planning. The replacement pilot used a new enrollment and separate child targets. Both runs used disposable lifecycle and timing data.
