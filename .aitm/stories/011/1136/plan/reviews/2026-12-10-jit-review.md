I'll review the packet read-only against the accepted Core scope, the leaf story, and the implementation base. First I'll confirm the draft digest and load the planning sources.

**PASS**

Draft SHA-256: `bbe7ca6a8447eb8b25440e558a8163ac45149f86f695925add123a037c2a9696`
Implementation base: `13d7b4dcb1e04c3f6d3523d4d127c1fa63d1200e` (`codex/490-1136`)

No actionable findings. Plan review only.

The packet matches leaf #1136 and the accepted EP21 phase prerequisite at planning publication `0945941c6c024b6dd621202b2456696ae1df0154`. It adds one optional, version-1 hosted phase capability beside the existing `ManagedLifecycleRuntime.resolve` contract, then forwards an allowlisted `ServicePorts` projection through the current lifecycle, review, evidence/sign-off, and `aitm test` handlers. `cli/app.py`, public command spellings, and result schemas stay as they are. `cli/test.py::handle` still has no `ports` parameter, and `verification/run.py::run_verification` already accepts one, so the installed process can resolve ports inside the handler.

Authority stays on the selected committed installation, the actual preflight, and `Workspace` story, binding, generation, and session custody. CLI and MCP inputs remain selectors. The plan refuses stale or foreign scope and does not accept runtime write authorization, preflight overrides, delivery overrides, policy overrides, or a new provider or MCP server. Local, Spike, epic, evidence-only, design-rework, and same-sign-off replay paths stay on their current Core contracts. The C87/C89 managed group remains a separate protocol.

The installed witness uses the existing non-editable wheel pattern, reaches the current `core.dev.review-candidate-current` guard, and checks absent and mismatched scope with no mutation. #1136 stays at 2.5 agent-hours. #513 keeps the four-agent-hour proof-only bound.
