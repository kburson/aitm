# Current trunk platform refresh

Exact trunk `0dd69077c7d9da3914bbf8e597e9d58dda757e9a` and tree `d7cb4a27f603be200a35039911980f410bab1f82`. The unprivileged local Linux arm64 process observer calibrated Git 2.43.0 and Git 2.51.2 at five starts each. All eleven measured native witness groups passed with 67 starts total, including setup, call, teardown and descendants.

| Witness | Git | Starts | Receipt SHA-256 |
| --- | --- | ---: | --- |
| G01 | 2.51.2 | 6 | `6a6f4317634302feafa425eac46d133ac8786c892fc4caaa3eb1ace1af8166fa` |
| G02 | 2.51.2 | 6 | `d658ea2f458e8915d4546351c0f39b82bf35efdb1c11ac7889c1ada2aef9f2dd` |
| G03 | 2.51.2 | 9 | `a4b92035b5b729cbc390181ca6d18310b5302f6692b6e4d2172a3d664712c609` |
| G04 | 2.51.2 | 2 | `65dde45f00b74777a2072f378cdf7ccfd96de1729554246c5eecb5b646a7f28b` |
| G05 | 2.51.2 | 5 | `2ec5838d2eaa380cc6126b5ccfac2020dae1b0315de3c6f52d44f20694676c51` |
| G06 | 2.51.2 | 7 | `b3dc0bd2e7fed9553beb2985404b6d5d98db9ba53fa30cea7b27363c07e787b0` |
| G07 | 2.51.2 | 7 | `df8517e109ad3b7c91eca8d888e6d25e217a6ce31731b8554fb4e2ea2665bcde` |
| G08 | 2.51.2 | 5 | `19d2e1e92af0851374f2728fe5b043d9e9537f780bc626aef4bd19eba7cb2a3a` |
| G09 | 2.43.0 | 6 | `28f260ed48694b7d8246cf16976bf99ab5122f0eac2a67f55d6c8ad07cb13aed` |
| G11 | 2.51.2 | 9 | `4d56eb329d3ecc46e0186fd23854fe913079606b5f2e2a6b705b0af7cc6710ac` |
| R02 | 2.43.0 | 5 | `dbd2e4621feed8e221d0d336ae1933193f2d59644f3ef6df6d76db2b81b19513` |

The exact Windows Server 2025 wheel and NTFS workflow passed with Git 2.56.1.windows.1 and nine observed NTFS starts. Receipt SHA-256 `a6a0237951bf10cf6d23e6ecb933419578f785841e8abc64756482128405383e`. [Windows workflow](https://github.com/kburson/aitm/actions/runs/47249366956)

The prior matched-source aggregate accounted for at least 123 starts against a maximum of 100. The prior macOS results remain diagnostic. The local host has SIP enabled and no authorized privileged observer. No complete macOS descendant observation is available for this trunk. The combined gate remains open. [Prior matrix](latest-witness-matrix.md) · [Mac observer probe](apple-observer-probe.md)

## Linux workflow tests

The exact same trunk passed 4,891 fake-backed workflow tests with zero Git starts and zero failed execs, including collection, setup, call, teardown and descendants. Core used the unit tree. The other suites used the exact eligible Linux fast/slow unit IDs.

| Suite | Tests passed | Receipt SHA-256 |
| --- | ---: | --- |
| Core | 1,891 | `558c785ba83ffe5764c02ebd0759dbaa7381f45e22447df7fcf93409f510133e` |
| Usage | 2,187 | `b133623c26e3d5f3a06101aa8fb82d5c1701ade3b0a59da4164188915ae90881` |
| CI | 728 | `821b3648e29472ee6286b7ca6061f86fa931af5dcfc09fc32b3aeda4a6cecb08` |
| Board | 43 | `6cc110700f51198c7b9af42940e3625f7a629dc56f0e691f562a9aa1d9b0cb4c` |
| Dashboard | 42 | `35a36bed3e513f7d2ba464cae1892c7c1382ceac5243bb7a6c162571d3038ac2` |

## Landed G02 budget follow-up

Exact trunk `a66daa507f7d34fda77dfedc8f433e20469c57a4` and tree
`6ab46e1e9640d7efcac4261980a90ac66973e29f` passed the eleven Linux witnesses
at **66 Git starts**. G02 reduced from six to five. Each witness remained
below 10. The same trunk recorded nine NTFS starts in the Windows lane.
[Windows workflow](https://github.com/kburson/aitm/actions/runs/47252207260)

| Witness | Git starts | Receipt SHA-256 |
| --- | ---: | --- |
| G01 | 6 | `8aa39dd3f1684d46b76b54e6b974d0cbdcb0d34cf6ba1b239942cf6ce5db1636` |
| G02 | 5 | `3c139578b03b3e109bde182117b2ce5266ea95430cbe61e992f4e49243aff671` |
| G03 | 9 | `4c3633887d564271369fc3df8a023f93c0682c6b4594d3c71c20d887ee7f6c69` |
| G04 | 2 | `54eae65d97be9c0f1460d9b1ec3e61c92d8e2e5ebdfe7af3b27f59993a250d6b` |
| G05 | 5 | `edd92e0cc0ee781142601afa820139ad348a32afc4f5f41d2d8311024e76b109` |
| G06 | 7 | `06f2b85338e3c2eb4c23de79b6e9c239691bebb1d326b68978af88744f150e30` |
| G07 | 7 | `3c39f10bff8262b67bbe1bdb373cd9bf431b3664e50221702138f74a9fe582b3` |
| G08 | 5 | `1a86bb7f19b02983e5d2837a0b581c253d0f7cebd09d0a20a1b54eda5df6a510` |
| G09 | 6 | `33f0cd0210691d6b48dc5ca6e480f4b8c75e3c3da6bf0c1d30a9a54418afbc32` |
| G11 | 9 | `48e63f212e432e4f0fc774aa6bb1f3059ed1402b312e9fc0b3a00eb533307ac9` |
| R02 | 5 | `338e24bc579742bb1e2379a5b96fc47584bdfde560ac37ad15918cccf4adb6a4` |

Windows receipt SHA-256 `319049a50733404d5ca4dda9f20a5c52d5460ed4d392867073387d1256add576`. Complete macOS process evidence is still open. The first disposable macOS runner probe confirmed read access to ktrace information and produced Endpoint Security output without establishing a parsed Git event. [Capability probe](https://github.com/kburson/aitm/actions/runs/47252152602)
