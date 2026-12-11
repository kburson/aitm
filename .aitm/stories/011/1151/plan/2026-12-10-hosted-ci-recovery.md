# PR #1152 hosted CI recovery

**Trusted exact-candidate verification passed.** The complete hosted rerun was [attempt 3](https://github.com/kburson/aitm/actions/runs/48570840067/attempts/3). The failed-jobs retry combined a candidate artifact named for attempt 2 with the retained attempt-1 baseline artifact. The collector correctly refused mixed-attempt custody. The full rerun produced the baseline, candidate, collector and attested evidence artifacts under attempt 3.

The read-only verifier was run from clean trunk at `e7fd060643959d3f86a1784ee579731e20e9ddfd`. The hosted synthetic merge `db5b06cea865ae3c9207d7e9728fee961af98a06` had the expected ordered base and head `93ffde2b07ac98d06d92561e8ca1bb3f84bdd71d`. Its tree `5b6e5986d7a0bec62c2e1de59d401ea99e4629ac` was byte-identical to the independently reviewed candidate tree. The reviewed-tree input applies to the changed declared test catalog. [Signed planning copy of the verifier receipt](2026-12-10-hosted-ci-verifier-receipt.json).

This verifies PR #1152's hosted delivery evidence. The recorder's live source qualification is tracked separately in #1153.
