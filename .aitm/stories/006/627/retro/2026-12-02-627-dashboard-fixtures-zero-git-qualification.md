# Synthetic dashboard fixture qualification

Forty-two dashboard cases and 59 subtests retain independent checkout parity, pinned receipt validation, actual evidence/snapshot/render logic, exact bytes, output custody, and 37 fresh Python CLI calls. The matched run dropped from 24.11 pytest seconds with 1,342 direct and 62 descendant Git starts to a median of 3.49 seconds and zero Git starts. Dashboard line and branch coverage with Python subprocess measurement stayed the same. The historical timing parity is a separate workflow. [Local evidence](https://github.com/kburson/aitm/blob/81ebca6fed7d158c549076dc95f4a1f28b3aac9e/.aitm/stories/006/627/retro/2026-12-02-627-dashboard-fixtures-local.md)

Exact draft 008f5233221adcf67a799a07383df564d0e2f8b0 against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge 677ba7f3ac15a7a3c8df111f9faac742e36fc584 and tree 3b35fe5953dff2023bd08dc5e4f76c65512d2834. Both hosted workflows, effort portability, Windows, independent exact Grok 4.7 source review and the trusted verifier passed. Hosted Core remains 1,494 unit and 16 integration and Usage 1,654 unit and 132 integration. [Repository CI](https://github.com/kburson/aitm/actions/runs/46829535457) · [Core CI](https://github.com/kburson/aitm/actions/runs/46829535466) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46829535404) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46829535657)

#627 stays Dev and #628 stays draft while remaining workflows exceed the cap.

- [Hosted readback](../attachments/2026-12-02-627-dashboard-fixtures-qualification/dashboard-fixtures-hosted.json)
- [Independent exact source review](../attachments/2026-12-02-627-dashboard-fixtures-qualification/dashboard-fixtures-source-review.json)
- [Trusted verifier](../attachments/2026-12-02-627-dashboard-fixtures-qualification/dashboard-fixtures-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-02-627-dashboard-fixtures-qualification/dashboard-fixtures-engagement.json)
