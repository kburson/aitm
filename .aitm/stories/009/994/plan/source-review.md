Independent exact source review passed for head `115c363a57b24970264445ddde7675be59ebb583`, tree `8452d05fc775703893780c9f8f14cdaa2b54ca57` and base `fc173eaa052ca3a94446735e161ce6cdacb40b41`. Binary patch SHA-256 `dbab0f145aef2b303556530ad668afa7546dbf2be387a260390fb1260af6a4af`.

All three focused workflow tests and the disposable native tooling fixture passed. Test data confirmed parents respect umask 027, stable chmod, inode and bytes survive retry, unique aliases and occupied paths refuse, and receipt publication comes after retention of changes. One exact filesystem row retired.

Independent cross-provider review passed. The exact native file-obstruction assertion retains its original obstruction bytes, with the separate stable directory fixture retaining the distinct binary payload. No roster or runner change.

Authenticated candidate CI [47337009295](https://github.com/kburson/aitm/actions/runs/47337009295) and [47337009273](https://github.com/kburson/aitm/actions/runs/47337009273) passed. Trusted verifier archive digest `sha256:8460de96271d53a411441eec95e03f7f940af832d9ae55a2b5a843accae411bb`. [Previous exact trunk CI](https://github.com/kburson/aitm/actions/runs/47336987385) passed.
