# PR #1424 · Off-platform independent review · 2026-12-23 UTC

[Repair](https://github.com/kburson/aitm/pull/1424) · [plan](../child-pickup.md) · [authenticated checks](../checks-1424.json) · [trusted trunk verifier](../verified-1424.json) · [installed evidence](../installed-1424.md). Both reviewers identified head 2ec988d396660d24caa567559c4b9b5a60bb4909, tree 1e756c78435001fa2deca19566c6ab6d0ff56f90 and base ca640e817bca1aa4966670f6344bfad802a63ce0. No control change. No native review. Primary inspection returned APR_PRIMARY_AUTHORITY_UNAVAILABLE. Two separate owner-approved private Grok 4.7 CLI sessions without tools, memory or web. Receipts verified one successful model call and one end turn each. Reviewers assessed supplied material. Codex independently authenticated the CI, preview tree and parents.

SAR round 11 ACCEPT engineering repair. HOLD #1420. Packet SHA-256 69e08e0850a473c136f943db72ef94ef79615c4d1bff370467ea08c7b8d2ef0b. Receipt 78f23d939eea9d019b59cfc11f4598a69f7c1a6504e878b80df8fa1e4893afeb. Four direct checks, separate child and parent coordinates, source, custody and read-only proof passed review. Defect and tree-only drift lack dedicated examples. Existing local and adoption modules have partial coverage outside #1045.

XPR round 12 ACCEPT engineering repair. HOLD #1420. Packet SHA-256 ee530ebf3c43ee820367cf78d03097069beca406a9a68621d3be11a2c1fbdfba. Receipt 2a40782f782fefded49f50f419f646b10c1135e638e57ab1ddb7681c9288981b. No blocking product findings. Diagnostics aggregate several causes. BoundPath currently has only path, digest and revision. Only revision refresh is allowed before the complete refreshed lease is fenced. Target.ref is the base ref and base is the pinned commit. Revisit this comparison if the model gains fields.

Codex disposition · accept both engineering approvals. Keep the leaf open. Both reviewers identified missing original observer matrix and authority tracing. The full run used fixture-code instead of fixture-remote. SAR requires independent fixture authority and signed evidence. XPR requires explicit binding of verified source and wheels. Both identified the changed policy. The [leaf plan](../leaf.md) explicitly requires the named reference pins and a separate synthetic policy. Retain the exact reference hashes and independently verify the synthetic differences. Never install real routing in the exercise. Re-run the controls on landed wheels, check acknowledgement and independent readback again. The unanchored optional audit failed before the separate anchored audit passed. No live credit, sibling advancement or broader bootstrap. Standard review budget exhausted.

## Agent Cost

| Review | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| SAR 11 | 9728 | 86259 | 19410 | 0.09990628 | Unknown |
| XPR 12 | 1152 | 94836 | 14991 | 0.09526596 | Unknown |
| Known subtotal | 10880 | 181095 | 34401 | 0.19517224 | Unknown |
