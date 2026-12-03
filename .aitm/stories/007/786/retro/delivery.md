# Delivery sign-off

- PR #790 landed directly as `8963c60c4fa2a9c954dd67063aa3fbe0a259de39` with tree `8c856f268181cd46ba8c587a33d08ddaf473ee11`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47061271513) passed.
- A Windows debug session follows only the process tree it launches and authenticates the actual executable handles. It reports fixture phase, Git descendant and exit information across the full observed lifetime. Hosted calibration sees a late Git child, a separate non-Git command and the controlled missing-executable refusal. The unchanged installed-wheel and NTFS witness records nine Git starts with zero Git descendants on Git 2.56.1.windows.1. The controlled refusal does not extend to arbitrary failed CreateProcess attempts.

- [The exact landed Windows dispatch](https://github.com/kburson/aitm/actions/runs/47061310056) repeated the five-start calibration and observed nine NTFS Git starts, all successful with no Git descendants. Normalized receipt SHA-256 `0b042c276375f1fc737aacb8e76bef2b3a3c6d07be56faaa03b26291b2a39e9c`.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | --- | --- | --- | --- | --- |
| Implementation, review and delivery | Unknown | Unknown | Unknown | Unknown | Attributable per-turn telemetry is unavailable; delivery and qualification receipts are linked above. |
