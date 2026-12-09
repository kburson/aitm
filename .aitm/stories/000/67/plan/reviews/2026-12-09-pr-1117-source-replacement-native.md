# Exact #67 installed qualification for PR #1117

The locked non-editable package was built from candidate `7b2baf71af4953010f596150acaa34ad0592bd59` and tree `5e978dad53d9efc7d1cfb2c82dbf6678b973b025`. It uses exact canonical JIT publication `28e9367f44382a7b33307976e8ebc5ae348f1223` and Plan blob `09d168ee7a362e0dda07b484b1997c6b2dd245f3`.

The three separately executed installed cases qualify authored sync and late activation, the provisional attempt and current Explain, and evidence-only rerun.

Core collected 90 integration cases out of 4061. Ruff, the external-call guard, and Git whitespace checks passed.

```text
========================= 1 passed in 83.88s (0:01:23) =========================
======================== 1 passed in 363.48s (0:06:03) =========================
======================== 1 passed in 251.32s (0:04:11) =========================
252 passed in 3.44s
3971 passed in 60.20s (0:01:00)
Measured 87 required Core files
```
