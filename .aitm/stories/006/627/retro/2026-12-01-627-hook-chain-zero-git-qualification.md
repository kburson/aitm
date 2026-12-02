# C12 hook-chain and C63 discovery isolation exact qualification

C12 preserves the real installed wrapper, Python hook entrypoint, and three exact foreign-hook stdin and exit-code checks. Three corrected C12 samples had zero Git starts with a 1.95-second median, compared with 16.39 seconds, 840 direct starts, and 29 descendant starts for the legacy case. C63 still installs the actual fixture wheel and exercises real metadata discovery and routing. The C12-then-C63 pairing passed under Git-exec denial and recorded zero Git starts in three corrected samples. Fresh comparable Core unit-only coverage stayed unchanged.

The initial C12 Linux case passed. It exposed a C63 test-isolation failure when both shared a process. The corrected C63 test gives each CliRunner invocation its own instance of the real discovery cache and restores the earlier cache. The independently accepted supplement, failing local control, and exact corrected reruns are retained. [Initial hosted Core run](https://github.com/kburson/aitm/actions/runs/46819697101)

[Exact local recovery evidence](https://github.com/kburson/aitm/blob/1b54418223e12857a74b63797499a6b82cd3b8e8/.aitm/stories/006/627/retro/2026-12-01-627-hook-chain-recovery-local.md)

Exact head b49f85c297ce95af27370d7af7e417e845f85d91 against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge 3e4d505c2a6aa19b03669422889178e586a7e920 and tree 9a08d5a8a183c6b3da5818fee268fe278bfccc47. Both exact hosted workflows, Windows wheel, effort portability, independent exact source review, and the trusted verifier passed. Hosted Core collected 1,485 unit and 25 integration cases, and Usage collected 1,647 unit and 139 integration cases. Both unit floors and strict integration shares passed. #627 stays in Dev and #628 stays draft pending the full-suite ceiling. [Repository CI](https://github.com/kburson/aitm/actions/runs/46820642556) · [Core CI](https://github.com/kburson/aitm/actions/runs/46820642578) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46820642675) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46820642673)

- [Hosted readback](../attachments/2026-12-01-627-hook-chain-qualification/hook-chain-hosted.json)
- [Independent exact source recovery](../attachments/2026-12-01-627-hook-chain-qualification/hook-chain-source-review.json) and [initial verdict](../attachments/2026-12-01-627-hook-chain-qualification/hook-chain-initial-source-review.json)
- [Trusted verifier](../attachments/2026-12-01-627-hook-chain-qualification/hook-chain-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-01-627-hook-chain-qualification/hook-chain-engagement.json)
