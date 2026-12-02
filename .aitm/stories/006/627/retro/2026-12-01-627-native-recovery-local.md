# Native containment missing-helper correction

Initial source head cd465086ad23eb88802d2934a632be5a41dee650 failed hosted Core CI on the unavailable Linux route. Production reported unavailable, retained lane-probe and preserved the planning tip. The new test also required a probe subprocess to appear, which was too strict when Bubblewrap could not launch. A disposable non-root Linux fixture with the helper executable unavailable reproduced the same empty-process assertion. [Initial Core CI](https://github.com/kburson/aitm/actions/runs/46808656771)

The corrected draft head 1a71f88b2805e5207cd3709827f0fc8e0c6165a8 checks that unavailable containment dispatches no verification process. The missing-helper control passed in 0.83 seconds with zero audited processes or Git starts. Across all nine fresh normal replacement samples, Git counts were zero. The medians were 1.87 seconds for native macOS, 1.65 seconds for qualified Linux and 0.83 seconds for default Linux. Both applicable Git denial controls still passed. Unit coverage and exact collection remained unchanged. The legacy scripts and production files match the earlier measured tree.

- [Initial exact local qualification](../retro/2026-12-01-627-native-local.md)
- [Missing-helper reproduction and confirmation](../attachments/2026-12-01-627-native-recovery-local/missing-helper-control.json)
- [Corrected candidate samples](../attachments/2026-12-01-627-native-recovery-local/native-local-evidence.json) and [per-node phases](../attachments/2026-12-01-627-native-recovery-local/native-node-timings.csv)
