Independent exact source review passed for head `2c5eb2587153cd589a10c44f40e6ac7d85506c8b`, tree `7d47ea2093ff7a37ed4f64101165bed5d519f37d` and base `de49c069ad282358928e2996fbd1c49426e83051`. Binary patch SHA-256 `9039a1245d9b4d9574d4eb14bc7f5e5c35030f9fced5232d8aee39e32c7af3f9`.

All 129 incremental index and adapter tests passed. Native Git confirmed exact NUL bytes against the old command even with ambient rename detection, both paths of a rename, removal, multiline and Unicode inputs, empty changes and whole-scope fallback when predecessor evidence cannot be used.

Independent cross-provider review passed. Its advisory was verified on the exact tree: the existing adapter explicitly includes --no-renames and -z, and test_git_adapter_contract.py asserts the full argument order. The independent native fixture confirms the actual byte contract. The final legacy Git row retired without adding a permission.

Authenticated candidate CI [47338355524](https://github.com/kburson/aitm/actions/runs/47338355524) and [47338355567](https://github.com/kburson/aitm/actions/runs/47338355567) passed. Trusted verifier archive digest `sha256:ee7fda085df9bbbdeede6a63961dc16141e8e2585526e3ddfbcd40b25e96b931`. [Previous exact trunk CI](https://github.com/kburson/aitm/actions/runs/47338333951) passed.
