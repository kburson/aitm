# Latest matched-source Git witness measurements

Exact landed `1968a6ac3794c3fba43afd0a7a558400a468a8d9`, tree `5f25de1ab91e9b6cc7fd823ed77d54b08960d98c` and SHA-1 fixture object format. Each counted integration exercises its selected production runtime. Linux arm64 traced the complete process tree and freshly calibrated both selected executables. macOS 26.6.2 arm64 used `/usr/bin/git` 2.54.0 (Apple Git-157), SHA-256 `b8763cf250e607a778bb4603cecb5b90338814d0a3dfcba0d57b1de242f610e9`. macOS traced Git's own starts and observed direct Python launches independently.

| Witness | Linux Git | Linux total | Collection/setup/call/teardown | Linux descendants | macOS Trace2 | macOS direct Python |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| G01 | 2.51.2 | 6 | 0/0/6/0 | 0 | 6 | 6 |
| G02 | 2.51.2 | 6 | 0/0/6/0 | 0 | 6 | 6 |
| G03 | 2.51.2 | 9 | 0/2/7/0 | 3 | 9 | 6 |
| G04 | 2.51.2 | 2 | 0/0/2/0 | 0 | 0 | 2 |
| G05 | 2.51.2 | 5 | 0/0/5/0 | 0 | 5 | 5 |
| G06 | 2.51.2 | 7 | 0/0/7/0 | 5 | 7 | 2 |
| G07 | 2.51.2 | 7 | 0/0/7/0 | 0 | 0 | 7 |
| G08 | 2.51.2 | 5 | 0/0/5/0 | 0 | 0 | 5 |
| G09 | 2.43.0 | 6 | 0/0/6/0 | 0 | 0 | 6 |
| G11 | 2.51.2 | 9 | 0/6/3/0 | 6 | 9 | 3 |
| R02 | 2.43.0 | 5 | 0/0/5/0 | 4 | 5 | 1 |

Linux observed **67** starts. The macOS probes reported **47** actual Git Trace2 starts and a per-witness diagnostic lower bound of **67** using the larger of direct and Trace2 counts. A macOS full descendant observer is required for an authoritative lane total.
 Windows Server 2025 observed **9** NTFS starts using `git version 2.56.1.windows.1`. Receipt SHA-256 `f962ddb11a17028eed68582aedfd1003c38f0aa2cf74cd424f3e229cda41b76f`. [Exact Windows workflow](https://github.com/kburson/aitm/actions/runs/47120979605)

Linux's complete local counts plus Apple's positive Trace2 starts plus the exact Windows lane already account for **123** starts against the combined limit of 100. This subtotal uses positive Git process evidence and omits unobservable macOS launches. The required multi-host total therefore remains over the limit. A host with complete macOS observation remains necessary.

- Linux `/usr/local/bin/git` git version 2.51.2, SHA-256 `b6791a085c511cf6b6ab3f79a4f1ed107cdcf27d8741d1bdb78222bff5507d46`.
- Linux `/usr/bin/git` git version 2.43.0, SHA-256 `068c11a6747b848c3ed35599f714250864d2bd94b4165d27770ce5c36e83894f`.

[Landed R02 observer and native hook verification](r02-hosted-observation.md) · [G11 budget delivery](g11-budget-delivery.md)
