# EP22 performance amendment review disposition

Historical scope for the read optimization. The [current release gate](2026-12-10-approved-measured-read-gate.md) supersedes the 150 ms release rule and #1146 dependencies.

[Round 2](reviews/2026-12-10-performance-replan-r2.md) independently passed the proposed work decomposition and authority boundaries. Commissioning the leaf and applying its amended projections require the active plan decision. The reviewer recommended an explicit owner decision on the 10-second fixture. The unchanged design says the unit suite is under 10 seconds without naming a worker topology or machine. The proposed eight-worker reference laptop and the timing rule for other qualification hosts are pending that decision.

The 135 ms criterion is the prototype checkpoint on the provisional one-story C49 fixture. It is distinct from C52's final 150 ms result on the declared release corpus. A failed feasibility checkpoint returns the implementation scope to planning. The source still needs an exact JIT, tested candidate and independent source acceptance. [Diagnostic findings](../../../000/68/plan/2026-12-10-baseline.md#follow-up-attribution)

The second review covers amendment SHA-256 `7247da7cb8c4a2302df2e49f54ba925fea481b9ecb5bf6c93fee63c7044906da`. There is no active new story, changed estimate, dependency edge, Develop admission or release operation yet.

The [read-path pickup draft](2026-12-10-read-path-pickup-draft.md) identifies the exact candidate paths and regression witnesses for the feasibility review. The five additional shared-file predecessors (#55, #240, #691, #831 and #1104) were read back closed and Done with merged PRs #1077, #1134, #716, #846 and #1116 respectively, each ancestral to the pinned trunk. All proposed product paths exist on that trunk.

## Owner decision and active scope

On December 10, 2026, Kendrick approved the eight-worker laptop fixture for the 10-second budget and explicitly required the full guarded unit suite on every host. This resolves the fixture decision. The numerical budgets and exact release qualification are retained. The sixth leaf is [#1146](https://github.com/kburson/aitm/issues/1146), scope key `EP22/C52-read-path`, rank 5. The 20.5-hour forecast is active and preserves the historical Refine estimates. The 135 ms condition is a feasibility checkpoint on the provisional fixture, separate from release-corpus acceptance.
