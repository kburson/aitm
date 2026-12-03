# R02 hosted ownership and process budget

PR #851 landed as `489097dedfae6da7ddd073855a9d7e940ff7949e`. The signed candidate tested `93ab5e5669e06e76f0e82416cf2fbac0c58ff21c` with reviewed tree `9fa2bb32cb337fccb6b68642b91a9149fc042516`. The process observation used `/usr/bin/git` (git version 2.56.1, SHA-256 `08ca4d2ee4d8915e86f1faaa52603752507c57af1d16d451dec9992bc9b6d801`), Linux x86_64 and Git object format `sha1`. The process observer calibrated against the same selected executable and source.

The native configured relative hook retained its exact production behavior. The required R02 witness observed five call-phase Git starts, four of them descendants, and one expected failed non-Git exec when executing the local script through its shell interpreter. G03 and G11 measured nine starts each in the same hosted job. Each requires at most nine per named witness.

R02 receipt SHA-256 `340c37c18ef1819fd084df454f14e1da3645a1e8d4ebea050c9c608e08ce8c26`. [Hosted Linux process receipts](https://github.com/kburson/aitm/actions/runs/47119328456/job/144298978579) · [Signed candidate](https://github.com/kburson/aitm/actions/runs/47119328347/attempts/1)

The combined required-host limit and complete Darwin observation remain open.
