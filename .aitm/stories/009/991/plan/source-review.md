Independent exact source review passed for head `cc81b0e46db3a9dd42dd750ecde5c8231baae0c2`, tree `e4ad7a8b09b5ec0780e99c1cb12194d015980e9a` and base `7abcd7a208f55dcc6a9d5811c17cf3cc0974c639`. Binary patch SHA-256 `15b6251e0c7fae6b463da6f76f45c375780e3cdf612b8f7b7bfd5881c9499eed`.

All 37 focused tests passed. Both disposable native fixture bodies passed for receipt bytes and native errors, restricted ignore-file reads, LF and CRLF parsing, exact mode and umask outcomes, and interrupted retry without overwrites. The directory/descriptor order and four exact retirements were verified.

Independent cross-provider review passed. The durability advisory is outside the migrated behavior: the two original idempotent mkdir operations performed no additional sync. The selected directory helper preserves that exact behavior and keeps the existing durable publication and file commitment operations.

Authenticated candidate CI [47335552493](https://github.com/kburson/aitm/actions/runs/47335552493) and [47335552347](https://github.com/kburson/aitm/actions/runs/47335552347) passed. Trusted verifier archive digest `sha256:6ecf20927231eda5a326703bc11ee0ec2017cbbeea115dab83a94e0b0d18a42f`. [Previous exact trunk CI](https://github.com/kburson/aitm/actions/runs/47335530591) passed.
