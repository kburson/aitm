# PR #1426 · Independent off-platform reviews · December 23, 2026 UTC

[Engineering PR](https://github.com/kburson/aitm/pull/1426) · [scope](planning-protection.md) · [design](../design/adoption.md) · [authenticated checks](checks-1426.json) · [trusted verifier](verified-1426.json)

Both reviewers explicitly accepted head 1c4021651429ba83976ea354cf08ea0860cede66 on trunk a7a36e665115d80e68dc55574b640b8309a936b9, preview d25d15bd06dd11511d4c44f88398c36d35aafde6, tree 5435a791625096f1bd0efc5650f9c0d187089312. Primary inspection returned APR_PRIMARY_AUTHORITY_UNAVAILABLE. Separate Claude Opus 5.5 private single-turn sessions without tools reviewed the supplied diff, tests, design, plan and evidence. Codex authenticated the remote evidence. No native GitHub approval claimed.

- SAR 9 ACCEPT. Two approved files, exact bracketed observations, scope, bypass restrictions, test outcomes and integration cap support engineering acceptance. Packet dc5d38627082ef8eae16dc2f5c5078b96346473601ee0c0dd33ea43334ef0505. Receipt 05a3ea81ee88dc0c53daa0409d60a88366aa7a8bc3443e82b93aea9d525f01a2.
- XPR 10 ACCEPT. No blocking source findings. Explicit injection preserves isolation and there is no mutation path. Packet f00e92edb8df5172c5073a3d0301c38f6246323515f54efaf02d53274a496724. Receipt 66c3317ded9ab072a4852e4dcfb742afbfb5186af71ad123075abc654971789f.

Codex disposition · Accept both within the provider scope. The installed RFC 8785 canonicalization exception inherits ValueError and is caught. Unknown ruleset metadata is tolerated. Callers must supply trusted pins and complete transport responses. Require new reads for future decisions. Retain the unresolved [Usage failure](https://github.com/kburson/aitm/actions/runs/51370832582/attempts/1) as an intermittent observation. Track recurrence separately. No causal finding or test waiver. The full second attempt passed on identical source.

Recheck rules, exact base, head, all workflow identities, job issuers and attempts. Pin this reviewed tree explicitly on the final verifier pass. Require ordinary manual merge and independent ordered parent, tree and target readback. Neither verdict closes #1402 or qualifies the private pilot.

## Incremental Agent Cost

| Review | Cached input | New input including cache writes | Output | List USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| SAR 9 | 2541 | 24337 | 5389 | 0.3029762 | Unknown |
| XPR 10 | 2541 | 24340 | 3419 | 0.2636002 | Unknown |
| Subtotal | 5082 | 48677 | 8808 | 0.5665764 | Unknown |
