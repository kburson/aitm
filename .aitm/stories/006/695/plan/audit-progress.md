# Integration and adapter audit progress

Guard comparison from the initial rollout at `dab04e8f3f24d58820fab97978d2baff9c2f7edc` to delivered trunk `c51161f2c3c21b99e799a063553d75d6abdfa96c`.

| Guard family | Starting legacy entries | Remaining legacy entries | Net retired |
| --- | ---: | ---: | ---: |
| git | 169 | 95 | 74 |
| gh | 16 | 0 | 16 |
| http | 2 | 0 | 2 |
| filesystem | 453 | 149 | 304 |
| sqlite | 9 | 1 | 8 |
| process | 48 | 13 | 35 |
| **Total** | **697** | **258** | **439** |

The remaining fingerprints span 73 tracked files. Static entries include repeated calls and conservative matches. Use exact source ownership to decide which entries require adapter migration. Use observed executions to establish the runtime budget.

| Largest remaining source groups | Legacy fingerprints |
| --- | ---: |
| `tools/ci/category_sweep.py` | 21 |
| `tools/ci/ci_fast_story_shadow.py` | 15 |
| `tools/qualification/isolated_grok_pilot.py` | 12 |
| `tools/ci/product_shards.py` | 9 |
| `packages/aitm-usage/src/aitm_usage/_monitor_journal_store.py` | 8 |
| `packages/aitm-core/src/aitm_core/store/workspace.py` | 7 |
| `packages/aitm-usage/src/aitm_usage/_isolated_qualification.py` | 7 |
| `packages/aitm-usage/src/aitm_usage/backup.py` | 7 |
| `packages/aitm-core/src/aitm_core/delivery/trees.py` | 6 |
| `packages/aitm-core/src/aitm_core/setup/init.py` | 6 |
| `packages/aitm-core/src/aitm_core/store/publication.py` | 6 |
| `packages/aitm-core/src/aitm_core/store/validation.py` | 6 |

Backup custody, snapshot filesystem, and typed GitHub verifier and release bootstrap changes have landed. The tracked legacy GitHub CLI and HTTP categories are empty. The Usage snapshot export now also keeps descriptor and authority operations under its selected filesystem. The selected watcher, linter, process-observer and restore queue, trusted replay, legacy export and Core Workspace binding boundaries have also landed. Scoped live GitHub qualification remains open. Continue against the [Core Git](core-git-residual-triage.md) and [Usage storage](usage-residual-triage.md) source triage to separate confirmed direct callers from entries already owned by native adapters. [External interface inventory](https://github.com/kburson/aitm/tree/trunk/docs/architecture/external-interfaces)

The exact signed #817 tree observed 1,879 Core unit and 29 Core integration tests on Linux (1.52% integration). Usage observed 2,182 unit and 140 integration tests. Both 92% unit floors and the strict Core integration share remain unchanged. Final matched C05 verification and duration refresh are pending. [Core lane plan](https://github.com/kburson/aitm/actions/runs/47109124501/job/144262798263) · [Usage floor](https://github.com/kburson/aitm/actions/runs/47109124611/job/144262799539)
