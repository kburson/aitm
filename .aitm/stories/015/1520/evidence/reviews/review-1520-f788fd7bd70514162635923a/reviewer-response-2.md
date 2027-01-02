---
story: 1520
level: "xpr"
artifact_path: ".aitm/stories/015/1520/design/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 2
agent: {"provider": "anthropic", "host": "claude", "model_id": "opus", "effort": "high"}
reviewer_session: "design"
submitted_at: "2027-01-02T13:26:19Z"
artifact_digest: "sha256:401529c8274bd3fdd3ad14d2b2c4c8bf8c2811498a6ec3613de6d014f5500a8b"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

No material findings.

The three prior findings are resolved in the native preamble. The verbatim body is preserved.

- **Prior F1 (authority state): resolved.** The preamble supersedes the body's earlier holds. It records:
  - implementation is authorized through Done for #1520 only;
  - existing gh authentication and native AITM are required;
  - the owner accepts the step 2 risk;
  - the local-backlog conflict is deferred;
  - issuance, security, hosted closure, release, #1504 and #1505 are excluded.

  It also states that the hosted PR-free fact-source proof remains open for step 2. That removes the ambiguity.
- **Prior F2 (links): resolved.** The links are declared non-authoritative and given an absolute external base. The original design is pinned by SHA-256. The preamble states that the plan's design digest refers to the original proposal, so a gate can bind the plan to the original proposal.
- **Prior F3 (completion gates): resolved.** The preamble lists the completion gates:
  - installed controls;
  - independent Opus XPR of design, plan and exact PR;
  - installed aitm test;
  - trusted exact-head CI;
  - verified merge parents and tree;
  - native delivery and agent signoff through Done;
  - issue and Project 24 verification;
  - accounting and cleanup.

**Substance and feasibility are unchanged and coherent:**
- variant separation with legacy non-upgrade;
- first-parent introduction lookup with hold on missing history;
- compare-and-swap with reconcile before retry;
- mixed-input rejection at the adapter, with Core independently checking eligibility.

The reproduced baseline is consistent with these rules:
- archive refusal;
- legacy and merge passing;
- shallow root missing, which maps to the history hold;
- unfiltered merge detected, which is the fault the adapter's archive-flag routing fixes.

The preamble's four-hour stop, which includes focused tests, is stricter than the body's rule and consistent with it. Test infrastructure stays external, and the plan covers JIT inputs.

The remaining step 2 dependency is an accepted owner risk, not a design defect.

SHA-256: 401529c8274bd3fdd3ad14d2b2c4c8bf8c2811498a6ec3613de6d014f5500a8b (repeated as supplied, not independently computed)

END-XPR