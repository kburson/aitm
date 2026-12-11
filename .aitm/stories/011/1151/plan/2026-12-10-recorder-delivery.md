# #1151 Recorder merge evidence

The recorder merged into trunk as `d9bc7c6432f6a2ae67dbaf58171a146617d7efe1`. GitHub's merged commit retains the ordered reviewed parents `e7fd060643959d3f86a1784ee579731e20e9ddfd` and `6e431ad5d0879b81bc6e547bf9032b090e0b69cb`. Its tree `690da479be6757a9edcd0127bb15fb5500125ec0` matches the synthetic merge tree verified by trusted CI.

The independent Codex source review approved this exact candidate after hosted validation passed. It ran 93 focused tests, independently verified all five historical pilot bundles, and confirmed that legacy transport compatibility preserves the new dispatcher-owned acknowledgment checks. Core CI passed its second attempt after an integration shard reached the first attempt's 15-minute limit.

Native user-gate capture is now on trunk. Production Actual still requires the installed source adapter and an enrolled prospective run.

[Recorder PR](https://github.com/kburson/aitm/pull/1152) · [Trunk commit](https://github.com/kburson/aitm/commit/d9bc7c6432f6a2ae67dbaf58171a146617d7efe1) · [Exact Core CI](https://github.com/kburson/aitm/actions/runs/48696691127/attempts/2) · [Machine-readable review and merge evidence](2026-12-10-recorder-delivery.json).
