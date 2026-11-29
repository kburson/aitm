# Independent source SAR for #613

Grok 4.7 completed one read-only call after readiness. The full submitted packet was verified in the transcript.

CHANGES REQUIRED

The first-effect path can mutate a literal target after the attempt is already closed. `execute_delivery` loads with `_load(authority, allow_closed=True)` and then admits and dispatches when the effective review and binding still match. It never requires `view.attempt.closed` to be false, and it never reads a review-stopped clock. In `reconcile.py`, `_reconcile` treats that same closed attempt as superseded authority only after a positive result already exists (`view.attempt.closed` beside review and binding equality). The author’s own predicate shows a closed attempt can still present the same effective review and the same binding identity, so `authority.require() == view.binding` does not keep the initial CAS on a current review-stopped attempt.

That breaks the #48 / C41 admission rule in the EP13 amendment and in `2026-11-29-48-planning-admission.md`: one single-use mutation, and only for the current review-stopped attempt and generation, after the durable claim. The hosted floors are intact and are not the defect: Core 1,261 unit + 106 integration (1,257 + 105 at the #49 base; +4 substantive units and 1 real Git CAS/interference/restart node) and Usage 1,644 + 142 both meet the 92% unit floor and `100 × integration < 8 × total`.

Identities: `kburson/aitm` story #48 C41, PR #613, target `codex/core-482-integration`, base `abe6ad4700a1df139d14f1fef322bda8238f0591`, head `427055190e1655b8b3b4d0b9dd1d2a66ab1e8555`, synthetic merge `d13b6ae788962f6bbc04af3e2aa1aef9b468aab0`, ordered parents `abe6ad4700a1df139d14f1fef322bda8238f0591` `427055190e1655b8b3b4d0b9dd1d2a66ab1e8555`, tree `992165d132aa169c618cbe94536637518c6c3cba`. Recorded UTC state: verifier `verified_at` `2026-11-29T15:55:40.273245+00:00`; readiness `createdAt` `2026-11-29T15:55:47Z`.

REVIEW COMPLETE
