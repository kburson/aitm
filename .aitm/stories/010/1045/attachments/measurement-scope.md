# Coverage measurement gaps

The corrected [Linux publication](https://github.com/kburson/aitm/actions/runs/47673884780/attempts/1) ties the expanded tooling measurement to trunk `287a58ffd17428d9b5cfd47f2c7bb4aeacea96cc`.

| Newly measured tooling file | Lines | Branches | Baseline disposition |
| --- | ---: | ---: | --- |
| `tools/ci/tia/baseline.py` | 411/420 | 67/70 | Above the 80% entry threshold |
| `tools/ci/tia/controls.py` | 409/429 | 82/92 | Above the 80% entry threshold |
| `tools/ci/tia/probe.py` | 38/40 | 6/8 | Added to the per-file recovery inventory |
| `tools/ci/tia/shards.py` | 83/83 | 6/6 | Above the 80% entry threshold |
| `tools/ci/tia/working_tree_run.py` | 54/66 | 8/10 | Meets the 80% entry threshold |

The published builder accepts tracked Python source in the Core, Usage, CI, board-sync and story-dashboard source trees. Its scope predicate requires a `.py` suffix. [Pinned scope implementation](https://github.com/kburson/aitm/blob/287a58ffd17428d9b5cfd47f2c7bb4aeacea96cc/tools/ci/coverage_site.py#L18)

- `tools/qualification/isolated_grok_pilot.py` is a separate macOS owner-authorized qualification runner. Its entry point requires the installed Grok executable and an authorized login file, and it runs through the disposable pilot path. The published Linux Python report excludes its directory. Per-file coverage is unmeasured. [Pinned pilot source](https://github.com/kburson/aitm/blob/287a58ffd17428d9b5cfd47f2c7bb4aeacea96cc/tools/qualification/isolated_grok_pilot.py#L513) · [Existing qualification evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/003/304/story.md)
- `tools/story_dashboard/dashboard.html` contains browser JavaScript. The Linux Coverage.py lane measures the Python renderer and the render tests exercise the generated HTML boundary. A browser JavaScript instrumenter would be required for a percentage on the inline script. Per-file JavaScript coverage is unmeasured. [Pinned dashboard HTML](https://github.com/kburson/aitm/blob/287a58ffd17428d9b5cfd47f2c7bb4aeacea96cc/tools/story_dashboard/dashboard.html) · [Pinned render tests](https://github.com/kburson/aitm/blob/287a58ffd17428d9b5cfd47f2c7bb4aeacea96cc/tools/story_dashboard/tests/test_render.py#L144)
