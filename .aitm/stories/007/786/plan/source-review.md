# Independent source review of PR #790

**Disposition** · ACCEPT the reviewed source and the exact hosted Windows receipt.

- Base `c62c65baac6eac131861f84d8b1fc9b35ee64f9a`
- Head `89fcf1c12f6211f9fb779eefa4051b6c00d40c8c`
- Reviewed tree `8c856f268181cd46ba8c587a33d08ddaf473ee11`

A Windows debug session follows only the process tree it launches and authenticates the actual executable handles. It reports fixture phase, Git descendant and exit information across the full observed lifetime. Hosted calibration sees a late Git child, a separate non-Git command and the controlled missing-executable refusal. The unchanged installed-wheel and NTFS witness records nine Git starts with zero Git descendants on Git 2.56.1.windows.1. The controlled refusal does not extend to arbitrary failed CreateProcess attempts. The exact landed Windows dispatch remains a separate required receipt.

[Exact candidate Windows run](https://github.com/kburson/aitm/actions/runs/47060613147) and [normalized artifact](https://github.com/kburson/aitm/actions/runs/47060613147/artifacts/15697297861).

Tested merge `5a80799bb2d69c0d1bf806ed69bff89f3e04c7d6`.
