---
story: 1457
level: "xpr"
artifact_path: ".aitm/stories/014/1457/design/delivery.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1457-design-xpr-20261225-child-direct"
artifact_digest: "sha256:69747b883429f100c5c553401a8b3cbdcda9d39cf86d3b34d832eca7af10b7a8"
finding_ids: ["F1", "F2", "F3"]
---
## Decision

revisions-requested

## Original response

REVISE

Kind: design. SHA256: `69747b883429f100c5c553401a8b3cbdcda9d39cf86d3b34d832eca7af10b7a8`

Reviewed the #1457 fragment against accepted #1455 outcome 2 and section 20. Live-effect prohibition, default denial, installed path, transport-only fake, unique claim, fresh-process observation, owner selection, eligibility by reference, and hold-without-delivery are sound. Three material findings remain open.

**F1.** Grant binding uses the wrong predicate. The text binds signed short-lived authority to actor, operation, intent, subject or pre-issuance identity, prior value, policy, and destination, and checks that grant at dispatch. Section 20 requires the intent digest, the subject or stable issuance identity, and the expected prior state, with wrong, expired, stale, and missing grants refused at send. Pre-issuance identity is a different value from the stable issuance identity that publication, transition, and close must use. A dispatch-time check can expire before send.

**F2.** The success unit is one operation. The text defines success as one installed operation and one verified effect, and applies the narrow-change, four-hour, and fresh design-plus-JIT gate when the first mandatory effect is unsupported. Section 20 requires the full route — draft parent, plan-entry child, membership, fields, publication, transitions, and close — with one effect on each, and that same gate for every effect the installed surface cannot support.

**F3.** Required rehearsal evidence is absent. Section 20 requires no resend of an uncertain mutation, a missing-proof refusal before close, an authenticated signing reader, signed receipts, Git and GraphQL readback, and an unchanged outside-scope result. The text requires rejection, reply loss, stale evidence, ambiguous holds, zero writes when already correct, and an authenticated reader. A pass on that set leaves the close rehearsal, resend prohibition, signed readback, and scope bound unproven, so outcome 20 stays unjustified.

No other material findings. The digest was taken as specified.