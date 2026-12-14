# Local M6 acceptance

[PR #1172](https://github.com/kburson/aitm/pull/1172) · [reviewed source](https://github.com/kburson/aitm/commit/b1e3645fe8849536ba1f4648e59c22fc4a8c6211) · [landing](https://github.com/kburson/aitm/commit/02c04f94a9739fb74776f48fa1b3de48e08f30dc) · [private checks](https://github.com/kburson/aitm/actions/runs/49212931225) · [trusted CI](https://github.com/kburson/aitm/actions/runs/49212931190) · [reviews](reviews.md)

Reviewed and landed tree `cdf4dd794e9820297e45569ffb32b191af678aa7`. The trusted base verifier passed at 2026-12-14T05:19:24.130354+00:00. CI archive digest `sha256:a0d96bd1a06608cc9031c044ebb08c8ae2b4119f51fbf13f651f6d5697c1de01`. The delivery coordinator accepts the controls under delegated review. File checks now require the documented TypeScript lane and hold other packages. The guard accepted ten additional exact calls in the local asset reader and private preview. The separate workflow has read-only access and builds inside the runner. Nothing in this disposition approves release or deployment.

The first source review caught lane ordering and missing coverage while CI wiring was in progress. The test reproduced the ordering defect before the fix. Both Python and the generator now check the same IndexRow schema pin. The disposable migration returned only the two approved IDs with repeatable snapshots. The installed Core route test exercises real extension discovery with simulated policy, installation context and server. A stubbed changed pin proves restart freshness. No machine policy was changed.

Local results include 51 Python tests plus 21 subtests, 16 Vitest tests with 300/313 lines, 66 file-check tests and Chrome desktop and narrow checks. A clean wheel installation without Node as a runtime dependency passed pip check and the demo smoke. Historical #139 retained 1208 ms Partial with independent verification. The offline preview rejected replacement by a different build at the same cutoff and pin. Fresh output directories passed. No live data was hosted.

- before manifest SHA-256 `c24fb374f9ecfb517c402fff94b4c36074d98ef0d090d2692778349c0f74e6cf`
- after manifest SHA-256 `ca9ff6fbb9aee89955d2a1eec28585aa783b54e59e5414065f1acb3dbd8ee365`
- synthetic manifest SHA-256 `deb21ef09641727d0477ba2940aa3f8fda65c58ea562a40d3704896ca8569e38`

Private build SHA-256 values

```text
83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df  aitm_core-0.1.0-py3-none-any.whl
660080a3c492cb09bd5b050e133627de0c9f556b23eeaae7e0f45b3b541cb1fc  aitm_viewer-0.1.0-py3-none-any.whl
0bd9a5299eb0f4f663b1178ed4f2bd79f6e9665bb6204ed47b1090c358c99ebd  requirements.txt
```

## CI recovery

The initial runner lacked the interpreter before the offline build. The fix installs Python first. The catalog now includes 13 fast units and five local publication tests. The first run on the final source then held on the unchanged Usage Monitor native inventory test in both Linux jobs. The isolated case and 100 stable local revalidations passed. Creating a sibling of the approved root changed one ancestor timestamp and reproduced the same hold without changing transcript bytes or identity. This is a plausible explanation, not proof of what changed on the runners. No Usage code, thresholds or existing tests changed. The exact revision was rerun.

## Post-merge checks

- [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49218880947) · success
- [Private viewer](https://github.com/kburson/aitm/actions/runs/49218531794) · success
- [CI](https://github.com/kburson/aitm/actions/runs/49218531809) · success

[Deferred work](https://github.com/kburson/aitm/issues/1171) includes live M2 parity and any real-data hosting. The [Cloudflare investigation](../../../../011/1171/cloudflare.md) is advisory only. Optional public distribution is last.
