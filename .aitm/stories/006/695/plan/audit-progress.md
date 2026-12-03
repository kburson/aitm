# Integration and adapter audit progress

Guard comparison from the initial rollout at `dab04e8f3f24d58820fab97978d2baff9c2f7edc` to delivered trunk `185e179fb5b7d709dff195805b59569f73113042`.

| Guard family | Starting legacy entries | Remaining legacy entries | Net retired |
| --- | ---: | ---: | ---: |
| git | 169 | 111 | 58 |
| gh | 16 | 0 | 16 |
| http | 2 | 0 | 2 |
| filesystem | 453 | 173 | 280 |
| sqlite | 9 | 1 | 8 |
| process | 48 | 14 | 34 |
| **Total** | **697** | **299** | **398** |

The remaining fingerprints span 80 tracked files. Static entries include repeated calls and conservative matches. Use exact source ownership to decide which entries require adapter migration. Use observed executions to establish the runtime budget.

| Largest remaining source groups | Legacy fingerprints |
| --- | ---: |
| `tools/ci/category_sweep.py` | 21 |
| `tools/ci/ci_fast_story_shadow.py` | 15 |
| `tools/qualification/isolated_grok_pilot.py` | 12 |
| `tools/ci/ci_incident.py` | 11 |
| `packages/aitm-core/src/aitm_core/store/objects.py` | 10 |
| `packages/aitm-core/src/aitm_core/store/workspace.py` | 9 |
| `tools/ci/product_shards.py` | 9 |
| `packages/aitm-usage/src/aitm_usage/_monitor_journal_store.py` | 8 |
| `packages/aitm-usage/src/aitm_usage/backup.py` | 8 |
| `packages/aitm-usage/src/aitm_usage/_isolated_qualification.py` | 7 |
| `packages/aitm-usage/src/aitm_usage/process_identity.py` | 7 |
| `packages/aitm-core/src/aitm_core/config.py` | 6 |

Backup custody, snapshot filesystem, and typed GitHub verifier and release bootstrap changes have landed. The tracked legacy GitHub CLI and HTTP categories are empty. The Usage snapshot export now also keeps descriptor and authority operations under its selected filesystem. Scoped live GitHub qualification remains open. Review the actual boundary ownership of the remaining rows against the accepted test and source indexes before filing further small stories. [External interface inventory](https://github.com/kburson/aitm/tree/trunk/docs/architecture/external-interfaces)

The exact signed #682 tree observed 1,867 Core unit and 29 Core integration tests on Linux (1.53% integration). Usage observed 2,180 unit and 141 integration tests. Both 92% unit floors and the strict Core integration share remain unchanged. Final matched C05 verification and duration refresh are pending. [Core lane plan](https://github.com/kburson/aitm/actions/runs/47087741830) · [Usage floor](https://github.com/kburson/aitm/actions/runs/47087741711)
