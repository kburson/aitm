# C50 runtime investigation

Draft [PR #1125](https://github.com/kburson/aitm/pull/1125) retains the 400 installed CLI syncs against one shared Git history. Local verification passed all four conflict and all four recovery cases, plus 109 affected unit tests.

On macOS arm64, Python 3.13.9 and Git 2.42.1, the first four writer pairs took 14.00, 14.69, 18.53 and 20.11 seconds. Every response reported verified publication with a distinct operation ID. A read-only trace counted 36 native Git processes for an eight-commit history and 100 for a 24-commit history. The [hosted Core lane](https://github.com/kburson/aitm/actions/runs/48454377416) reached its 15-minute limit.

The planning gate walks the full history for recorded tip and candidate validation. With a fixed root, cumulative history visits grow quadratically as the workload adds commits. The hosted Core integration lane has a 15-minute budget.

At the 900-second local cutoff the bare planning ref contained 56 commits, including two setup commits and 54 workload publications. The exact hosted git-2 lane was canceled at the configured limit while running its locked shard. The other Core test lanes passed. [Local timing samples](2026-12-09-local-matrix-timing.txt) · [Git process observations](2026-12-09-native-history-observer.txt)

Admission is held at Test pending an approved path to complete the full workload. The exact draft remains open. [Linux job](https://github.com/kburson/aitm/actions/runs/48454377416/job/148838621175) · [Authenticated plan](2026-12-09-pr-1125-core-plan.json) · [Hosted run record](2026-12-09-pr-1125-core-run.json)
