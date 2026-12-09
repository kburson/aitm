# Exact #1114 compatibility qualification for PR #1118

The locked non-editable package was built from candidate `82a53501f5274f115b353dad499924f0e5c96613` and tree `153c5ba13311268198d65f6faa3fc678b6e3e6eb`. It uses canonical Plan publication `32606d366ee5a3fcec84d699053b2043a9dd7add` and Plan blob `5da6f22b833558f05e54391775c078abfe7eeaa9`.

Core collected 90 integration cases out of 4077. Ruff, the external-call guard and Git whitespace checks passed.

```text
44 passed in 2.24s
3987 passed in 53.56s
Measured 87 required Core files
packages/aitm-core/tests/integration/test_spike_source_review.py::test_installed_review_stops_only_on_exact_current_test_to_review_proof[False] PASSED [ 50%]
Both installed variants passed in authenticated Core CI run 48418598619 (shard jobs 148713665065 and 148713665099).
```
