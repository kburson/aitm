# TIA controls rebind review hold on the current draft

The owner authorized one additional independent Grok 4.7 plan review. At predecessor 89d1ccadd25668d8c94f460a2ab1ad27a424081a, the single composed two-file patch produced exact prospective tree 6e57153c4aaa3a832f26ce54b99e7d4c6eccd7b7. The snapshot assertions following the shared fixture helpers were identical before and after the proposed patch. The live 63-case baseline had 861 direct and zero descendant Git starts. No patch was applied to the draft.

The reviewer returned FAIL on the premise that seed_tree only accepts individual path components and cannot construct intermediate trees. The exact helper partitions raw paths at each slash and recursively creates mode-040000 intermediate trees. A local countercheck built equivalent root, tools and ci trees independently through Dulwich for both before and after leaf sets. It matched all six object IDs and raw tree bodies, including the nested executable, symlink and raw rename paths. The countercheck leaves the independent FAIL in force.

A further plan review with the exact recursive helper and countercheck requires owner authorization. C71 has separate plan acceptance. #627 remains Dev and #628 stays draft.

- [Plan review verdict](../attachments/2026-12-02-627-tia-controls-current-hold/plan-review.json)
- [Exact submitted packet](../attachments/2026-12-02-627-tia-controls-current-hold/plan-review-packet.md.gz)
- [Tree countercheck](../attachments/2026-12-02-627-tia-controls-current-hold/tree-countercheck.json)
