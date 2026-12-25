---
story: 1448
level: "xpr"
artifact_path: ".aitm/stories/014/1448/plan/reader.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1448-plan-xpr-01"
artifact_digest: "sha256:ef4cbc3e869d556af9f060cead10381c272b2800f55714eb5081c9535acba831"
finding_ids: ["F1", "F2", "F3"]
---
## Decision

revisions-requested

## Original response

# XPR · #1448 plan · round 1 · REVISE

Kind: plan  
Digest: `ef4cbc3e869d556af9f060cead10381c272b2800f55714eb5081c9535acba831`  
Design: `f335068941e613f8e365f9c7fb8ed28de3a1cd09b9a3419955e0afb51a841ff8`  
Reviewer: Grok 4.7 High, independent of Codex

Document stage. Closing these findings means amending the plan text. No implementation is required for this round.

## Verdict

REVISE. Three material findings are open.

## F1 — Installed success conflicts with pinned `verified`

The supplied Core pin fails `verified` when `str(grant.repository) != binding.namespace`. `Grant.repository` is the positive repository id. `Binding.namespace` is the issuer numbering namespace, a different field from the repository name. Step 4 requires that `project-backlog` action to disappear, so `verified` must return true. Step 3 forbids Core edits.

Amend the plan. Capture the Core binding before the success run. Continue only when `namespace` is the decimal fixture repository id. Inject a grant that uses that id, equals the captured binding on every field, and meets the design name, visibility, and id checks. If the captured binding cannot pass this predicate, stop, record the boundary, and leave Core at wheel `8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14`.

## F2 — Payload derivation can dispatch writes

Step 3 derives the acknowledgement from the operator Admit path, `Projection.stages`, and SET. That operator submits mutations. The design treats the four payloads as comparison data.

Amend the plan. Build Admit plus the three empty-prior SET payloads in memory, in the operator’s stored payload form, and digest them with the existing digest function. Never send them. Count any such send in the zero-mutation and zero-reader-write evidence. Verify the detached signature with the independent issuer verifier over the canonical acknowledgement bytes.

## F3 — Red list misses the helper’s blind spots

Installed `_read` ignores unknown field ids and never checks the pinned viewer, archived state, public visibility, or an open project. Step 2 does not name those rejects, so a port of `_read` can go green and still accept evidence the design rejects.

Amend the red spec with: one foreign extra field, a truncated `fieldValues` connection, a viewer id other than the pinned reader, an archived item, a closed project, and a non-public repository. State that `observe` uses the new fixed item-id query and does not call `_read`. On every reject, return `None` or false. Do not raise. Exceptions outside `OSError`, `ValueError`, and `RuntimeError` escape recovery and drop the pending-action result.

## Resolved

None.