# Delivery sign-off for #48

The Codex delivery coordinator signs off on [PR #613](https://github.com/kburson/aitm/pull/613) at `2026-11-29T16:13:59.178859+00:00` after verified integration delivery of C41. It establishes a single-use shared planning claim, exact target CAS, checkout interference fencing, and recovery of positive target history. Aggregate trunk admission is tracked independently in PR #605.

GitHub and Git verified integration landing `be8557d1e104718688cdf014c676513a4594ef49`, ordered parents `abe6ad4700a1df139d14f1fef322bda8238f0591` and `d30388bfba4f36812323b79b11d4487945f42af6`, and reviewed tree `9930066497ca5440ecee371da446689fe67f0fb5`. The hosted synthetic merge was `eda4b74115018a9dd05110f7bb93f9a2a5b041c3`. [Exact landing](../plan/2026-11-29-pr-613-delivery.json).

[Repository CI attempt 1](https://github.com/kburson/aitm/actions/runs/46281628819/attempts/1) · [Core CI attempt 1](https://github.com/kburson/aitm/actions/runs/46281628803/attempts/1) · [Trusted verifier before readiness](../plan/2026-11-29-pr-613-verifier-before-readiness.json) · [Independent post-readiness SAR](../plan/2026-11-29-pr-613-source-sar.md) · [Trusted verifier against reviewed tree](../plan/2026-11-29-pr-613-premerge-verifier.json) · [Seven branch gates](../plan/2026-11-29-pr-613-branch-gates.json).

| Full unique hosted Linux collection | Unit | Integration | Total | Strict ratio |
| --- | ---: | ---: | ---: | --- |
| aitm-usage | 1,644 | 142 | 1,786 | 14,200 < 14,288 |
| aitm-core | 1,263 | 106 | 1,369 | 10,600 < 10,952 |

This leaf adds 6 deterministic unit cases and one installed Git contract for shared planning readback before target CAS, refusal of a pre-existing checkout, a lost target acknowledgment followed by an ordinary advancing commit, durable checkout interference fencing, preserved untracked bytes, and single-effect recovery. These are manual delivery records. Runtime transition and implementation clock are both false.

## Agent Cost

| Agent and observed turn | Cached input tokens | New input tokens | Output tokens | Verified billed cost |
| --- | ---: | ---: | ---: | --- |
| Codex coordination and implementation | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 first source SAR | 3,200 | 26,969 | 15,515 | Unknown |
| Grok 4.7 qualifying source SAR | 3,200 | 37,537 | 10,436 | Unknown |
