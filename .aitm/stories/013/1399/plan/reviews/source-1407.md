# #1399 · Independent source review · 2026-12-22 UTC

[PR #1407](https://github.com/kburson/aitm/pull/1407) · [Accepted plan](../2026-12-22-1399-migration-history.md) · [Trusted CI](../verified-1407.json) · [Installed evidence](../installed-1407.md)

Off-platform Grok 4.7, no native approval submitted. Primary unavailable. First attempt reported missing context and hit the turn limit without verdict. Preserved private receipt SHA-256 4f69ffef8b187417853437c1f2e679be885da6eed4cf63c8bf063c8c884b6fa6. One recovery removed duplicate context and retained the complete accepted plan, CI summary, installed evidence and exact patch. Verified the packet digest and patch, one model call, one turn, success, matching identities and both verdicts. Receipt SHA-256 1118103faf6ff31df5723461aa923cb5d8a7283133281d27f19f75183d843929.

## Independent verdict

SAR: ACCEPT
XPR: ACCEPT

2026-12-22 UTC. Head `e3b9920c3ac377c3201d957e21182a9a51fd5253`, tree `d4c86798e58db333ba7328cbd3be50e07b51ee9c`, base `5a2b0f7897272eae3c89d2b16337d6c9d44b798f`, bundle `01d4c1d267140ff322c47d8998184f25a6e6637bf9a57ee45aa63db42c7385f7`. No production grant. `#1402` stays the live-adoption gate. Pinned evidence is `e3c942db5f4f188f846b89ee7d02ab97a543665c` only.

No material findings.

The patch matches the accepted plan. `core.children.reconciled` accepts only a nonblank basis plus distinct positive child IDs, keeps the basis unopened, replaces that parent’s membership in file order including header fallback, and leaves reverse claims and later adds in place. Empty membership clears only that side. Historical mode is a single `read-only-<sha256>` opt-in. Approval is the byte-identical `aitm-history-approval.json` on the declaration’s first parent, with prior config not opted in, distinct code and planning refs, and the planning tip unable to authorize. Payload construction and later reads use that same parent binding. The receipt pins code revision, declaration, workflow, prefix, and deviation. Done records without lifecycle stay archived bytes under reserved IDs. The frozen non-epic pairs and read-only identities fail closed on graph edits, direct append, pickup, dependency credit, and signoff. Normal declarations are unchanged without the opt-in. The experimental digest is not compiled into product code.

Tests cover malformed snapshots, conflicts, cycles, unrelated siblings, witness and pin mismatches, same-commit and parent-less approval, recomputed deviation, store/ref/policy/workflow drift, archive immutability, and an unpatched synthetic cutover. Local evidence is 56 focused tests, Core unit 5177, 9 integration cases, Ruff, and installed rehearsal: 803 identities (801 streams including `#1403`–`#1406` plus two read-only), 104 legacy pairs, 744 parents, 1,437 dependencies, 52 holds, matching receipts, and backup restore to `87ff5bfd1f9e15c88deeb4e73c6c20154bfbf6bb`. Exact-merge Core CI `51090238216` is the passing gate for this head.
