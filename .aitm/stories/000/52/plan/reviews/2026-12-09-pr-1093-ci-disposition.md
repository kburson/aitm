# PR #1093 initial hosted candidate disposition

Core CI run `48253079027` tested head `1300693354a6f812dab53c0cc8497cd6dbdcdda0` on integration `9dc1f92a58a6050135447a09a2a36de797bb621b`. Synthetic merge `05d71896d82b42e3871bb0e2aed813e748ab6504` has tree `4cc5a12dbeab931cb9c44e541602f28fbfc3bb2a`.

All three new C45 installed cases and the hosted unit shard passed. The four hosted Git shards each found a regression in an earlier Spike native fixture. Both source-review cases and both archive-closeout cases attempted the newly guarded Develop to Test edge without declaring the dedicated registration guard in their fixture profiles. The committed C45 JIT makes that declaration mandatory and tests the refusal when it is absent. The affected fixtures need the current profile declaration while keeping their existing typed registrations and original verification and closeout assertions.

Return #52 to Dev with the PR still a draft. Reproduce the four failures, update the affected fixtures, and rerun all four alongside the new C45 cases and the standard candidate checks. Independently review only a healthy exact replacement.

[Core CI run](https://github.com/kburson/aitm/actions/runs/48253079027) · [Authenticated run record](2026-12-09-pr-1093-ci-round-1.json)
