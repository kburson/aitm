# #1420 · Spike 2 · Restoring pickup without PR mutation

2026-12-23 UTC · Codex · Recommendation for separate approval. [Impact and controls](pickup-extent.md) · [Original gates](leaf.md).

**Keep the transition engine. Connect issued-child evidence in Core first, then provide a narrow GitHub pickup adapter for already prepared resources.** Require an existing independently observed branch and draft. Missing resources must hold. Never create them as a side effect of pickup. A fake coordinator can exercise this contract without live grants.

## Experiment

Ran the installed transition engine twice using the C97 prepared_context unit fixture on the [same wheels](installed-1423.md). Replaced its simulated provisioning effect with a callback that read the published intent, checked its bytes and returned the exact intent digest, a fake existing-draft reference and a pinned read. Preserved the fixture's synthetic pickup guard, binding proof and verified publication. No PR or branch client was present.

| Variant | Outcome | Final state |
|---|---|---|
| Exact | Publish → read → verify binding → enter | Dev, attempt recorded |
| No receipt | Unavailable | Plan |
| Wrong intent digest | Unavailable | Plan |
| Incorrect retained read digest | Conflict | Plan |
| Binding authority withdrawn | Unavailable | Plan |
| Foreign binding generation | Unavailable | Plan |

All five negatives avoided Dev entry and attempt creation. The preparation intent was already published in the synthetic store. A failed observation therefore needs safe retry, even with zero PR writes. The experiment pinned the intent itself. A real adapter must additionally pin independent resource evidence. It supplied neither a real child guard nor an external readback.

## Alternatives

| Option | Assessment |
|---|---|
| Wire GitHub to the Core test provider's provisioning adapter | Incomplete and outside authority. [The fixture](https://github.com/kburson/aitm/blob/ca640e817bca1aa4966670f6344bfad802a63ce0/packages/aitm-core/tests/support/c100_fixture.py#L238-L282) calls an adapter whose [service](https://github.com/kburson/aitm/blob/ca640e817bca1aa4966670f6344bfad802a63ce0/packages/aitm-core/src/aitm_core/managed/provision.py#L944-L997) can reserve and dispatch branch and draft effects. The child guard still fails. |
| Switch to local pickup or seed Dev | Invalid qualification. [Local eligibility](https://github.com/kburson/aitm/blob/ca640e817bca1aa4966670f6344bfad802a63ce0/packages/aitm-core/src/aitm_core/machine/local_pickup.py#L65-L68) excludes the required remote. [The local shortcut](https://github.com/kburson/aitm/blob/ca640e817bca1aa4966670f6344bfad802a63ce0/packages/aitm-core/src/aitm_core/machine/transitions.py#L186-L194) also excludes issued entries. |
| Add an unrestricted session resolver or return arbitrary services | Unnecessary authority. It would let a pickup grant carry unrelated operations and would leave child scope validation unresolved. |
| Retain existing Core validation and restrict pickup to evidence reads | Preferred. [Core's preparation contract](https://github.com/kburson/aitm/blob/ca640e817bca1aa4966670f6344bfad802a63ce0/packages/aitm-core/src/aitm_core/machine/preparation.py#L214-L300) already supports repinning and verification. The experiment exercises both acceptance and refusal. |

## Proposed sequence

1. **Prove the child evidence source first.** Use one enrolled synthetic parent in Dev and one issued child. Trace exactly where the accepted parent plan, child checklist, JIT coverage, implementation lease and source are retained. The [JIT command](https://github.com/kburson/aitm/blob/ca640e817bca1aa4966670f6344bfad802a63ce0/packages/aitm-core/src/aitm_core/cli/plan.py#L219-L268) records against the story's accepted plan. The child evaluator uses the parent's plan. Require explicit, independently verified correspondence. If any required record cannot be produced or read, stop and identify that missing contract before writing an adapter. Do not infer equivalence from matching numbers.
2. **Core guard.** Reuse evaluate_pickup_basis at the pinned snapshot. Check reciprocal enrollment, current parent Dev, accepted entry and policy, approved checklist and coverage, active lease, attempt, generation, exact source and target. Include every supporting read in the transition fences. Prove refusal on paired substitutions, missing scope and drift. Preserve standalone, epic and local behavior.
3. **Installed GitHub adapter.** Restrict Runtime.resolve to the typed pickup route and current authenticated holder. Construct only the existing preparation and implementation-binding services. Read independent evidence for the exact pre-existing branch, draft identity, head, base and target. Recheck session, lease, evidence and stop before entry. Deny missing or stale resources, generic grants and any attempt to provision. Test with zero mutation calls. Keep the dedicated ordinary merge observer separate.
4. **Requalify #1420.** Exercise actual parent before leaf with installed packages and fake transports. Require the missing-guard refusal, mandatory validation, 14 ordered results, receipt, publication, acknowledgement and independent readback. Keep later children held.

This sequence leaves estimates and work items unchanged. Reassess the four-hour leaf limit and review budget before implementation. Eight review rounds already used. No new bootstrap scope, provider activation or acceptance change. Both studies are diagnostic only. Partial Actual and Codex costs remain unknown. No additional external review calls.

Private experiment and normalized output SHA-256 follow. Reproduce with test_c97.prepared_context, dataclasses.replace on the preparation and guard callbacks, then transition and replay on a fresh context per variant.

    2bda668e94a30315f84c8a385befbf0126646017cb9db425680143eb7ac1edb1  read.py
    6b53dfbf3d887df21678c8a57a8d16942881f2b2c39c5e0e92f35504d7397b9f  read.result
