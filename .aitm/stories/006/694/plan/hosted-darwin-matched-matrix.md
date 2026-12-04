# Matched Git process results with hosted Darwin observation

Exact source `cd0bfb34d23cb1ab6af36029d7162b6b2737dc1b` and tree `a294cbb487383838155b50f8711db529908f8a0f`. Linux arm64 calibrated Git
2.43.0 and 2.51.2. Hosted macOS 26.7.2 arm64 calibrated Apple Git 2.50.1
and its shim and developer images. Windows Server 2025 used Git
2.56.1.windows.1 and measured nine NTFS starts.

| Witness | Linux starts | Darwin starts | Darwin disposition |
| --- | ---: | ---: | --- |
| G01 | 6 | 6 | observed |
| G02 | 5 | 5 | observed |
| G03 | 9 | 9 | observed |
| G04 | 2 | 2 | observed |
| G05 | 5 | 10 | over-budget |
| G06 | 7 | 9 | observed |
| G07 | 7 | 14 | over-budget |
| G08 | 5 | 5 | observed |
| G09 | 6 | 12 | over-budget |
| G11 | 9 | 9 | observed |
| R02 | 5 | 5 | observed |

The combined count was **161 against a maximum of 100**. Darwin G05,
G07 and G09 exceeded the limit of fewer than 10 per witness. The
positive calibration and complete process observations do not qualify
those over-budget runs. The 4,891 zero-Git Linux workflow result has
its own exact-source receipt in the [platform refresh](current-trunk-platform-refresh.md).

[Hosted Darwin roster](https://github.com/kburson/aitm/actions/runs/47255604098) ·
[Windows receipt](https://github.com/kburson/aitm/actions/runs/47255858063)

The three named Darwin overages are tracked as #876, #875 and #874.
The combined limit still requires broader process reductions.

## Exact-source Linux workflow observation

The same source passed 4,897 eligible workflow tests with zero Git
starts and zero failed execs across collection, setup, call, teardown
and descendants.

| Suite | Tests passed | Receipt SHA-256 |
| --- | ---: | --- |
| Core | 1,891 | `140453d1aec6667083e37e172d45881e121d2b3d6a7fbf10ca1daf03c3534292` |
| Usage | 2,187 | `af1e76abe8b1805b1852d04b0d2bf7981f7222d12c21eb62d9a507f8322234b1` |
| CI | 734 | `1df5f895d75fbcb1a1c1fd2389ea8809b88bebec449748045a7b25cb0651a5be` |
| Board | 43 | `aaa2ee819403d0a3797ffe652734709098f6d678b23335453aa496d027dd28bd` |
| Dashboard | 42 | `b681be9860e553ab969023770b349d8e875bfc069beb8ae6c3b6f855a1e5b688` |
