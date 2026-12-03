# Integration and adapter audit progress

Guard comparison from the initial rollout at `dab04e8f3f24d58820fab97978d2baff9c2f7edc` to delivered trunk `c52a977b6ab8ee58d45959421fecf0f366f9af48`.

| Guard family | Starting legacy entries | Remaining legacy entries | Net retired |
| --- | ---: | ---: | ---: |
| git | 169 | 93 | 76 |
| gh | 16 | 0 | 16 |
| http | 2 | 0 | 2 |
| filesystem | 453 | 141 | 312 |
| sqlite | 9 | 0 | 9 |
| process | 48 | 13 | 35 |
| **Total** | **697** | **247** | **450** |

The remaining fingerprints span 70 tracked files. Static entries include repeated calls and conservative matches. Use exact source ownership to decide which entries require adapter migration. Use observed executions to establish the runtime budget.

| Largest remaining source groups | Legacy fingerprints |
| --- | ---: |
| `tools/ci/category_sweep.py` | 21 |
| `tools/ci/ci_fast_story_shadow.py` | 15 |
| `tools/qualification/isolated_grok_pilot.py` | 12 |
| `tools/ci/product_shards.py` | 9 |
| `packages/aitm-usage/src/aitm_usage/_monitor_journal_store.py` | 8 |
| `packages/aitm-core/src/aitm_core/store/workspace.py` | 7 |
| `packages/aitm-usage/src/aitm_usage/_isolated_qualification.py` | 7 |
| `packages/aitm-core/src/aitm_core/delivery/trees.py` | 6 |
| `packages/aitm-core/src/aitm_core/setup/init.py` | 6 |
| `packages/aitm-core/src/aitm_core/store/publication.py` | 6 |
| `packages/aitm-core/src/aitm_core/store/validation.py` | 6 |
| `packages/aitm-usage/src/aitm_usage/monitor_control.py` | 6 |

The tracked legacy GitHub CLI and HTTP categories are empty. Continue against the [Core Git](core-git-residual-triage.md), [Usage storage](usage-residual-triage.md) and [CI tooling](tooling-residual-triage.md) source triage to distinguish confirmed direct callers from operations already owned by native adapters. The [exact CI incident](ci-incident-test-disposition.md) and [CI tooling test dispositions](tooling-test-dispositions.md) identify which assertions require native runtimes and which belong to fake-backed policy tests. [External interface inventory](https://github.com/kburson/aitm/tree/trunk/docs/architecture/external-interfaces)

The exact signed #857 candidate observed 1,891 Core unit and 29 Core integration tests on Linux, or 1.51% integration. Usage observed 2,195 unit and 140 integration tests. Both 92% unit floors and the strict Core integration share remain in force. Final matched C05 verification and duration refresh are pending. [Core lane plan](https://github.com/kburson/aitm/actions/runs/47123677275/job/144314120822) · [Usage floor](https://github.com/kburson/aitm/actions/runs/47123677328/job/144314121797)
