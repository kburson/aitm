Independent exact source review passed for head `908c395e55433d2b61b70faa9c0b03d8bb3a9199`, tree `43767ed1ee598a679f86a3788df99a4dcb0ee7f0` and base `a7a993b14f6f82925398f64de72aa898e124ae67`. Binary patch SHA-256 `db81bc63059840af85e3ff9cc059df28bd2d01fdef72b096cadbd1d8ec87e30d`.

All 137 focused portable tests passed. A disposable native Git fixture exercised the selected runtime, exact remote bytes and failure, and the normal and legacy-trim common directory paths. Dispatch validation and receipt-fence ordering were preserved. The fixture is isolated to the Linux developer suite.

Independent cross-provider review passed. Its advisory concerns the reporting helper, which compares exact policy permission entries. Repository.common_directory keeps its existing permission and adds an optional keyword that is accounted for in the reviewed full source diff. The default native path behavior remains unchanged.

Authenticated candidate CI [47331495277](https://github.com/kburson/aitm/actions/runs/47331495277) and [47331495296](https://github.com/kburson/aitm/actions/runs/47331495296) passed. Trusted verifier archive digest `sha256:4f1052d01f4ff0bb9db10fc9b168680351b48026de3437bb7dd0aab4359b2364`. [Previous exact trunk CI](https://github.com/kburson/aitm/actions/runs/47331472211) passed.
