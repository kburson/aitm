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
