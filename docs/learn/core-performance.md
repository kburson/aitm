# Core installed performance qualification

Start the explicit C52 qualification by reinstalling the current Core checkout with the lockfile and non-editable mode. Run the reference transition in its own invocation before starting the remaining qualification fixtures. Record both results and all failed attempts. The same suite is suitable for a copied test harness against an installed wheel. Regular Core CI retains the direct guarded unit lane and its existing test classification.

```sh
uv run --locked --no-editable --reinstall-package aitm-core --package aitm-core pytest -q -s \
  packages/aitm-core/tests/performance/c52_performance_budgets.py::test_local_transition_budget
uv run --locked --no-editable --package aitm-core pytest -q -s \
  packages/aitm-core/tests/performance/c52_performance_budgets.py \
  -k "not test_local_transition_budget"
```

Set `AITM_C52_REFERENCE_LAPTOP=1` for the named performance fixture. It uses an Apple M1 Max, arm64 macOS 26.6.2, Python 3.13.9, and the locked Core test dependencies. The reference read runs use the ordinary PATH Git installed for the baseline. The transition trials select the installed Xcode Git 2.54.0 (Apple Git-157) directly using `xcrun --find git`. This runs native Git without the command shim and leaves the rest of the CLI and transition unchanged. Running on other hosts still verifies the whole guarded unit suite and records command and transition elapsed time.

| Reference measurement | Limit |
| --- | ---: |
| `show` on the warm local backlog index | 1,200 ms median |
| `list` on the warm local backlog index | 1,100 ms median |
| Full `explain` from bound Dev to Review | 2,200 ms median |
| Local backlog-to-Design transition evaluation and commit | Each of five runs under 1,000 ms |
| Entire guarded unit suite with eight workers | Each of five runs under 10 seconds and median at or below 9 seconds |

CLI reads include interpreter startup and process exit. The fixture checks the exact indexed tree, story row, and the complete Dev-to-Review explanation, including the two unknown guards. Cold index rebuild, the local transition’s full CLI wall time, and the observed host load around that lane are recorded separately. The transition fixture confirms a new Git commit and the resulting Design state. It has local-only planning and performs no remote publication, provider actions or external verification. Performance tests live outside the unit guard so their parent may launch a fresh installed CLI or pytest process.

The unit controller independently collects the guarded inventory and compares it with every worker inventory and all successful call phases. On the reference laptop it first runs the complete guarded suite with the same eight workers and verifies its receipt. It records that setup time separately from the five measured runs. Temporary worker probes verify the same unit audit hook refuses network and process calls. The xdist pin belongs to the test dependency group. It is absent from the installed runtime requirements. The runtime identity probe starts outside the checkout and records the installed launcher and distribution RECORD hashes. The full guarded suite must run on every qualification host.

The read limits use two sessions on the pinned baseline and the next 100 ms ceiling above 125% of each command’s largest relevant observation. Compare the median of five complete candidate runs per command. Preserve all samples and rebaseline only against independently reviewed fresh baseline evidence. Keep the candidate and released-wheel test definitions identical. [Measured-gate evidence for #68](https://github.com/kburson/aitm/blob/40b74237a/.aitm/stories/000/68/plan/2026-12-10-c52-frozen-reference.json)
