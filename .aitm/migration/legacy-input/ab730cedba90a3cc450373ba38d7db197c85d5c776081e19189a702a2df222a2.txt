# Story #636 delivery sign-off

[PR #701](https://github.com/kburson/aitm/pull/701) merged to `trunk` at `cd6603aefcfe8403a1c962a94d604e8516a590d6`. The ordered parents are the trusted base `240e322cfed39ee24fd82458b16e20e60876648c` and verified head `604f55e536af9c741b65c6abaebdb81bb2b0ee57`. GitHub’s synthetic merge `b9d2ea43965fdf8b53e4f8107edb21cd58f55b9a` and the landed merge share tree `e70f6fd99494ca3604f4fe0a27a096e8b5684592`.

Claude Opus 5.5 approved `728639d422787ce3e5b1ca4bcd207953ff3da26e` with zero blockers. The verified head added an empty commit to retrigger Actions after delayed PR events used stale merge references. A direct tree comparison confirms that it contains the exact approved content. The source review and release check confirmed that the change is limited to watcher tests, shared fixtures, and the test category catalog. The 136 new catalog entries are fast units. [Claude’s re-review](../attachments/2026-12-02-delivery/claude-rereview-728639d4.md)

The watcher-only runs passed 142 macOS arm64 and 144 Linux arm64 unit cases. Each reported 506/506 lines and 184/184 branch exits for `host_watch.py`, exceeding the 90% floor for both metrics. The focused mutation replay caught 73/76, with only the declared equivalent survivors L05, L06, and Q08. [Exact coverage and mutation evidence](../attachments/2026-12-02-delivery/claude-reviewed-watcher-evidence-728639d4.json)

The PR's 15 hosted checks succeeded, including the existing native macOS gate. The delivered verifier passed from the clean trusted base, with the live tested tree bound to the reviewed tree. The exact landed commit passed the `trunk` CI and portability push workflows. [Trusted verifier result](../attachments/2026-12-02-delivery/final-trusted-verifier.json) · [Trunk CI](https://github.com/kburson/aitm/actions/runs/46956267233) · [Trunk portability](https://github.com/kburson/aitm/actions/runs/46956267237)

The board’s Linked pull requests field records merged PR #701. Follow-up testing for the other units remains in the registered per-file stories. The saved behavior-first guidance captures the independent invalid-input cases, positive boundary checks, fail-loud fakes, and focused regression controls used here. [Per-file acceptance and test strategy](../plan/2026-12-02-per-file-coverage-acceptance.md)

## Agent Cost

| Agent or evidence scope | Observed engagement | Cached input tokens | New input tokens | Output tokens | Provider-reported USD |
| --- | --- | ---: | ---: | ---: | ---: |
| Codex implementation, local verification, and closeout | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent plan and source reviewers | Unknown | Unknown | Unknown | Unknown | Unknown |
| Claude Opus 5.5 test review and re-review | Unknown | Unknown | Unknown | Unknown | Unknown |

The retained review and CI receipts establish delivery outcomes. Verified token counts, engagement, and billed story cost are unknown.
