# Independent source SAR for #609

Grok 4.7 completed one read-only call after readiness. The full submitted packet was verified in the transcript.

CHANGES REQUIRED

The story #608, pull request #609, rank-15 EP13 producer repair does not fully enforce the atomic recovery contract on replay. The repository is kburson/aitm. The base is `298467edb41cba639faa6f9283c5351fd0b4c4a9`, the head is `8be5796625677642ecb7f1c4b3ca50681aaa0cc4`, the synthetic merge is `792bc22b7d7fcf23fa035ef24fb2db3b9ac77bef`, the ordered parents are those two commits, and the tree is `4cd225cb9fe2b7694b42fbf09227c90f9b4ac840`.

`validate_core_batch` in `packages/aitm-core/src/aitm_core/reducers/evidence.py` admits only the trio `core.session.ended`, `core.session.started`, and `core.attempt.implementation-rebound`, and it checks the story, operation, holder, generation, binding, branch, and source. The replay does not use that gate. `fold_attempt` in `packages/aitm-core/src/aitm_core/reducers/attempts.py` calls `check_implementation_predecessor`, which only checks that one prior start, one replacement start, and one end share a session name and recovery id, and that the prior binding, branch, store, and source match. It never checks the replacement binding, branch, source, or operation id. It also never checks the end generation or binding, or that `recovery_id` is the rebound envelope's operation id. `_rebound` then advances the generation while preserving the allowance, used time, and clock mode. A folded log can therefore grant the new implementation generation even when the three facts disagree. That is the authority the amendment says publication and replay must withhold.

The hosted floors and external-node classification hold. Core is at 1,219 unit + 101 integration = 1,320, and Usage is unchanged at 1,644 + 142 = 1,786. Both stay above the 92% unit floor, and both meet `100 × integration < 8 × total`. The one new external node is the real Git bind, recover, and restart in `tests/integration/test_c608.py`. The capture readback extends the existing C35 node. The lease staging, exact manifest retention, and stale former-holder refusal are present on the installed paths, but the replay hole blocks acceptance.

REVIEW COMPLETE
