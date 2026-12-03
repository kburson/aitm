# Integration and adapter audit progress

Guard comparison from the initial rollout at `dab04e8f3f24d58820fab97978d2baff9c2f7edc` to delivered trunk `0f53cd414e5e09c09738f4e4863d331c7821cf94`.

| Guard family | Starting legacy entries | Remaining legacy entries | Net retired |
| --- | ---: | ---: | ---: |
| git | 169 | 111 | 58 |
| gh | 16 | 2 | 14 |
| http | 2 | 2 | 0 |
| filesystem | 453 | 207 | 246 |
| sqlite | 9 | 4 | 5 |
| process | 48 | 17 | 31 |
| **Total** | **697** | **343** | **354** |

The remaining fingerprints span 85 tracked files. Static entries include repeated calls and conservative matches. Use exact source ownership to decide which entries require adapter migration. Use observed executions to establish the runtime budget.

| Largest remaining source groups | Legacy fingerprints |
| --- | ---: |
| `tools/ci/category_sweep.py` | 21 |
| `packages/aitm-usage/src/aitm_usage/export.py` | 15 |
| `tools/ci/ci_fast_story_shadow.py` | 15 |
| `packages/aitm-core/src/aitm_core/store/workspace.py` | 14 |
| `tools/qualification/isolated_grok_pilot.py` | 12 |
| `tools/ci/ci_incident.py` | 11 |
| `packages/aitm-core/src/aitm_core/store/objects.py` | 10 |
| `tools/ci/product_shards.py` | 9 |
| `packages/aitm-usage/src/aitm_usage/_monitor_journal_store.py` | 8 |
| `packages/aitm-usage/src/aitm_usage/backup.py` | 8 |
| `packages/aitm-core/src/aitm_core/store/sync.py` | 7 |
| `packages/aitm-usage/src/aitm_usage/_isolated_qualification.py` | 7 |

Backup custody and snapshot filesystem changes have landed. Export and the remaining typed adapter stories still have distinct delivery gates. Review the actual boundary ownership of the remaining rows against the accepted test and source indexes before filing further small stories. [External interface inventory](https://github.com/kburson/aitm/tree/trunk/docs/architecture/external-interfaces)

The earlier signed Linux Core collection observed 1,818 unit and 28 integration tests, with a 1.52% integration share. The corresponding Usage gate observed 2,171 unit and 135 integration tests. The final matched verification and runtime-duration inventory remain pending. [Core run](https://github.com/kburson/aitm/actions/runs/47056731259) · [Usage run](https://github.com/kburson/aitm/actions/runs/47056730986)
