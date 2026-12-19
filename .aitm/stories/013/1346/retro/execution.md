# Research sign-off for #1344, #1345 and #1346

December 19, 2026. Codex completed all three offline investigations. The research decisions are [projection](../../1344/retro/findings.md), [issuance](../../1345/retro/findings.md) and [migration](findings.md). Keep #1249 and #1243 open. No product change, implementation approval, source PR, installed qualification, hosted effect or cutover.

## Inputs and limits

- Trunk f4c112179b6a5473460eebf70ea1cb101ddcd45f and isolated local candidate 67b44d1dd862378301844c14412be5b06b03a33b. The latter remains outside trunk. Use the candidate issuer as an injected provider when comparing trunk Core because trunk lacks that adapter.
- Planning 0e1a3e11091a03fffb4d5492b20115abb13d3b6b. The subsequent board reconciliation at e3ac60296 did not change scope counts.
- Private probe bundle spikes-1344-46 contains runs.sh, scripts, output logs and checksums. The runner selects each checkout's Core and GitHub sources explicitly. Use the Python 3.13 workspace environment, C and W pointing to the pinned trunk and candidate checkouts, D pointing to a fresh copy of the bundle and PY to the interpreter. Run bash runs.sh, then verify-scope.py against the planning checkout and pinned revision. Feed a complete Git archive of the same revision to fullscope.py. Keep raw materials private.
- The two runs matched byte for byte on projection, issuance and three existing controls. Workers were re-created in memory over shared fake state. Interruption points model loss of process-local state. This does not measure OS crashes, installed-client behavior, live network races or branch protection.
- One independent Grok 4.7 review passed the three narrow experimental conclusions. The reviewer inspected the synthetic probe sources, candidate logs and trunk migration log. It did not rerun experiments, independently inspect the full planning census or approve any implementation. CLI receipt reported one successful grok-4.7-build call. SHA-256 c8af55a8c3ab6f685a9e2ac222deb431dd51a5aa20735f8557956ed024d3318f.

## Agent Cost

| Scope | Cached input tokens | New input tokens | Output tokens | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex shared investigation | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 shared evidence review | 9,728 | 16,593 | 6,722 | 0.02664988 | Unknown |

Record this shared review once. No per-story attribution or parent rollup. Partial coverage from session observations starting 15:41 UTC. Actual effort by spike is unknown. All three concluded within their individual two-hour limits.
