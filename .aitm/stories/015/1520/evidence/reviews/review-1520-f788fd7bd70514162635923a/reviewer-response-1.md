---
story: 1520
level: "xpr"
artifact_path: ".aitm/stories/015/1520/design/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "anthropic", "host": "claude", "model_id": "opus", "effort": "high"}
reviewer_session: "design"
submitted_at: "2027-01-02T13:25:50Z"
artifact_digest: "sha256:0aa82cf3da5852427857a48e02f49540e0d525ff7bee2ff2cf8d8fa09b8b4c5f"
finding_ids: ["F1", "F2", "F3"]
---
## Decision

revisions-requested

## Original response

**REVISE**

**F1. The authority state is stale.** The wrapped text still says "external proposal awaiting implementation authority and native adoption," "Owner authorized detailed planning only," and "Before any implementation return this condition for explicit disposition." It also says "Before edits the owner must accept…" These conditions are now met, but the native artifact does not say so. A gate reader must choose between the document's own blocking language and unrecorded outside authority.

Add a native disposition preamble that keeps the verbatim body intact. It should record:
- implementation is authorized for #1520 only;
- the owner accepted the risk of step 2 failure;
- the local-backlog branchless archive conflict is deferred;
- existing gh authentication is required;
- no issuance, security or #1504/#1505 scope is granted.

State explicitly whether the hosted PR-free fact-source condition is covered by the accepted step 2 risk or still open. Nothing in the packet settles this.

**F2. The links will not resolve from the native location.** Links such as `../design.md` and `../feasibility/report.md` resolve relative to wherever the native document sits. They do not point into the original external packet. This increment is about evidence a later planner can recheck after cleanup, so the design's own basis should not be this fragile.

Pin each reference to the external packet by immutable identity (commit or path plus SHA-256), or state where the native copy lives. Otherwise, mark the links as non-authoritative pointers.

**F3. The completion gates are incomplete in the artifact.** The story requires installed controls, independent Claude Opus review, CI and native delivery. The acceptance section lists the fixture and control outcomes but omits CI and native delivery as completion gates. Add them so completion is checkable from the native document alone.

**No finding on substance.** Scope, the variant separation, legacy non-upgrade, the first-parent introduction lookup, the compare-and-swap and reconcile behavior, and the stop rules are coherent and feasible. The reproduced baseline (archive refusal, legacy and merge passing, shallow root missing, unfiltered merge detected) matches the design's stated hold-on-missing-history and mixed-input rejection. The four-hour estimate is tight but protected by the hold rule.

SHA-256: 0aa82cf3da5852427857a48e02f49540e0d525ff7bee2ff2cf8d8fa09b8b4c5f

END-XPR