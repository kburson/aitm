# AITM #1101 implementation-author retrospective

**Delivered**

**Signed** by the Codex implementation agent on 2026-12-09. Confidence 5/5 for the qualified behavior on the exact landed tree.

PR #1109 landed as `e5dd3e538ff41f09de18f68bd8c2f980b81674c8`. I verified the Git object, its tree `d02846f99814cfbb9002638410e872eb0a32a20f`, and its ordered parents `78a6eb76576361cf4c3fb1ad9ec1e0fd0964ce70` and `cb54cdadd7f7f2e94ccdfc4db5d0768d593845be`. The accepted JIT publication is `d11908544c564c400116b7a1e732e07db55bb92e` and the plan blob is `b001b67f9eb3a6e76e79662a12f98f6369a286bd`.

The installed evidence holder observes the exact integration by a separate Git actor through C39 and authors one atomic delivered C42 close. The original unverified close and the subsequent delivered close retain separate operations, signed bytes, and timing. Before the second closure, the historical reader authenticates the original alone. Afterward it authenticates both even when the private lease is unavailable or the target has advanced. The stopped reconstruction preserves the original terminal clock and adds no clock event. The active rerun launches once and adds one terminal clock event.

The first frozen candidate could overlook a substituted retained C39 receipt when replaying the new C42 close. I reproduced the defect using detached commits on a genuine disposable Git fixture. The landed reader selects the causal observation from the original C42 preimage and authenticates the receipt and its registered origin against the later approved snapshot. Nine detached counterexamples passed in each final local fixture, including missing and replaced receipts and substituted registered operations. All disposable refs remained unchanged during those reads.

## Qualification

- Exact local frozen wheel passed 218 affected tests and 16 pinned incumbent cases, including both installed C45 variants. Core unit verification passed 3,842 tests and all 87 strict coverage floors. Ruff lint and format, the external-call scanner, and Git whitespace checks passed. [Local verification](1101-implementation/VERIFY.md)
- Fresh installed local stopped and active fixtures signed at `b3013eac03c6e7ef3055daa200dc998591d5eded` and `c8c664d006b0a893b9b4a5df8f99f1a6da943f27`, respectively. Both passed literal Git integration, the live refusal matrix, independent dual historical readback, and exact installed replay after later target movement. [Local proof index](1101-implementation/cb54cdadd7f7f2e94ccdfc4db5d0768d593845be/local-proof-index.json)
- Final shared active at `69c80f0a3f1e72d4ea6d8a3029619b81e79153b2` lost the C39 acknowledgement. Final shared stopped at `64c90c58a0560c1e73d9f8bbedbc064a1b18594c` lost the C42 acknowledgement. In each disposable file-backed Git fixture the operation actually committed, the installed command reported publication pending, and a fresh read recovered and verified the same operation without another append. [Shared proof index](1109-native-proof-index.json)
- Independent source review passed all nine source packet shards for candidate `cb54cdadd7f7f2e94ccdfc4db5d0768d593845be`, synthetic merge `4aff94adbcd4372c63b1e4e1f6f564cbfd87a4a5`, and the landed tree. Hosted Core CI and CI passed, and the trusted premerge verifier passed on the same source identities. [Independent review](1109-source-result.json) · [Hosted Core CI](https://github.com/kburson/aitm/actions/runs/48349916495) · [Hosted CI](https://github.com/kburson/aitm/actions/runs/48349916629) · [Trusted verification](1109-verifier-premerge.json)

## Agent cost

| Agent | Cached input tokens | New input tokens | Output tokens | Cost |
| --- | ---: | ---: | ---: | ---: |
| Implementation author | Unknown | Unknown | Unknown | Unknown |
