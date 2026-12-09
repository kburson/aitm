# Exact #67 installed qualification for PR #1117

The locked non-editable package was built from candidate `a8347102a1a02a936f017c9e4823119a65f98f2b` and tree `da89b93c4937b1d8a4ed49c4ecab5ec1f6940254`. It uses exact canonical JIT publication `28e9367f44382a7b33307976e8ebc5ae348f1223` and Plan blob `09d168ee7a362e0dda07b484b1997c6b2dd245f3`.

The three separately executed installed cases qualify authored sync and late activation, the provisional attempt and current Explain, and evidence-only rerun.

Core collected 90 integration cases out of 4061. Ruff, the external-call guard, and Git whitespace checks passed.

```text
252 passed in 5.80s
======================== 1 passed in 323.28s (0:05:23) =========================
======================== 1 passed in 456.21s (0:07:36) =========================
======================== 1 passed in 121.57s (0:02:01) =========================
3971 passed in 77.54s (0:01:17)
Measured 87 required Core files
```
