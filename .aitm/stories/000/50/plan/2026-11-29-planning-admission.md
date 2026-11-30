# C43 Planning admission

Project 24 moved #50 from Ready for Planning to Planning. The coordinator sent the mutation at `2026-11-30T03:33:43Z`, observed completion at `2026-11-30T03:33:44Z`, and read back the open issue in Planning at `2026-11-30T03:33:44Z`. #483 is in Dev under its [published checkpoint](../../../004/483/plan/2026-11-29-dev-admission.md) at `57523fd197c802aced47edfecda06d5617254c41`.

The [accepted C43 scope](../../2/plan/core-implementation-plan.md#c43-durable-resident-action-queue-and-replay), [configured-workflow amendment](../../2/plan/2026-11-26-configured-workflow-implementation-plan.md) and [legacy policy decisions](https://github.com/kburson/aitm/blob/510d3e5655fd41c9247fb21a25de3da9bb78036a/docs/architecture/legacy-sdlc/policy-decisions.md#resident-actions-and-evidence-authenticity) apply at live rank 10 and 4 implementation agent-hours.

| Closed, Completed and Done prerequisite | Delivered PR | Verified ancestor of EP14 base |
| --- | --- | --- |
| #14 | #548 | `c2182edb675e2ac12675c360a976a6b5ebd856ed` |
| #17 | #557 | `30552dd22c88167887da6b89f0d4b453aba77a37` |
| #22 | #564 | `a31e18ff1dd7036d921ce8e6208f3c33b0888bf6` |
| #37 | #586 | `961eeadea49af380f99a5903bcec6a0b81e50fba` |
| #40 | #593 | `318f6d116ef4260c1723f94d4078ee7903231425` |
| #42 | #601 | `cf814522221adf8f7782778feccb11e9cca155f9` |
| #74 | #569 | `fb23ebeb2b36f61e6c6bdfbc67ccc18df3d81359` |

C43 targets the tree-identical integration seed `1d2d69dc1eaae804dc644dbe57bd06571221fa49` of draft #616.

1. Test the runner contract first. Use the retained historical workflow, action identity, owner and version, and terminal incarnation where applicable. Cover restart before dispatch, missing or incompatible capability, stale results and duplicate replay.
2. Require verified shared history and exact correlation for shared effects. Dispatch outside planning locks, require idempotent or fenced provider behavior, and revalidate before append. Reuse C31 and C42 authority and keep terminal intent in the atomic closeout transaction. C85 owns retirement policy.
3. Exercise installed `aitm sync` and `aitm actions retry` with the real Git store. Prove restart after publication with no authored changes and preserve unavailable-route refusal. Use deterministic unit coverage for provider outcomes. #64 owns package discovery. M2 owns provider transport proof.
4. Keep the candidate draft through both exact hosted qualifications and trusted verification. Verify both hosted 92% unit floors and strict integration ratios. Obtain independent exact Grok 4.7 source acceptance after readiness and enforce branch gates.

This manual bootstrap records no runtime transition or implementation clock. Implementation requires a separate Dev checkpoint on origin/planning.
