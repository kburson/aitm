# Delivery sign-off

- PR #746 landed directly as `8c276404692acb4121d4b54ad5a60a364eae676e` with tree `aac7371f5ac11a785e0894cdd2a6b18690b87e65`.
- Independent source review, signed candidate CI and the exact [trunk run](https://github.com/kburson/aitm/actions/runs/47051151104) passed.
- Usage atomic no-replace and exchange now use the host filesystem adapter. Native adapter witnesses validate inode and byte outcomes on the qualified hosts. Fake workflows cover EEXIST handling and restoration after interrupted or unconfirmed publication. The corrected restore retains the staging directory when rollback durability cannot be verified.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | --- | --- | --- | --- | --- |
| Implementation, review and delivery | Unknown | Unknown | Unknown | Unknown | Exact verification coverage is recorded above. Attributable per-turn telemetry was unavailable. |
