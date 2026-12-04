# Exact trunk Linux Git process receipts

Source `2d2b038d0cdc889bd267c3471e8eea9943c00438` and tree `3525ecb50e69505de06e1961829a6169059c0fd0`.
Linux arm64, calibrated Git 2.51.2 and distro Git 2.43.0. The local
observer accounts for collection, setup, call, teardown, and descendants.

## Named witnesses

| Witness | Git starts | Receipt SHA-256 |
| --- | ---: | --- |
| G01 | 6 | `1dcfeab3d38f6e6fb6274599040feec3f7f1e9c8392db8c4c74b00dfe871f725` |
| G02 | 5 | `955d145f7d1215ef2def3852c4fe970882342dc0b683a044dd7881e074184874` |
| G03 | 9 | `6dc79cb518b4821c67f35cef6983850edc2c894d09c12d50c1db0d367b4949db` |
| G04 | 2 | `3a6a5c516219e87b0c4069dc6e4eaa9673246fb5cb5c1868489dd988d1bc2b66` |
| G05 | 5 | `ea473163608ca4ba429704c9195455693772fe7a46d940fe0c239290b7987a80` |
| G06 | 7 | `9278474c16d55a5c692fdcac83c3d5d38bd231a530097a358bcbd40a51f9a3b7` |
| G07 | 7 | `1d469251eab343791c97ae3eebbde6488f61b5a7e242218b5d8eeb04254074a4` |
| G08 | 5 | `011f9e36fa185175e4fd0087f7c77acd5679246f6d6e08ee6fbf9175d36b566b` |
| G09 | 6 | `cf036dba11b0935a36387f4ca41695474998bc32ab381631b380bd47220ec9db` |
| G11 | 9 | `a53b4ae3eb0a75cac8a6856da4e1baff0c5eb5fff1aed6152adfa134860868f8` |
| R02 | 5 | `b6a4c02e41b51c49658c98a0c3a636950519dae406d28625ddbd13f04f94270e` |

All eleven Linux witnesses stayed below ten starts. Linux totaled 66.
This refresh ran no hosted macOS or Windows jobs. The prior
[matched three-host roster](hosted-darwin-matched-matrix.md) measured
161 against the maximum of 100. Its Darwin G05, G07, and G09 overages
and the combined cap remain open.

## Zero workflow launches

| Suite | Tests passed | Git starts | Failed execs | Receipt SHA-256 |
| --- | ---: | ---: | ---: | --- |
| core | 1,891 | 0 | 0 | `4ccfba889ca5c2325f9d81cf944740a44a23ec98ab8ab24619c02bc1f39edd27` |
| usage | 2,187 | 0 | 0 | `adbd9eb9726e4dd49cfced329555b418bfbe763ec397bea098b4330e4a1cc4c2` |
| ci | 736 | 0 | 0 | `9c914ac87f7ee878843f7b2e994dec4d910f3a981f92888083cd2f07feb29949` |
| board | 43 | 0 | 0 | `79d36bfa2e190f8902ea57c63dd343b5cef14722ad3d5122729a92f066272cbf` |
| dashboard | 42 | 0 | 0 | `009898fada82ad153aa2d4d06dd99e05da053ba11d2aa466760387f7d910460f` |

The 4,899 workflow tests are Core unit tests and the eligible Linux
fast and slow unit IDs for Usage, CI, Board, and Dashboard.
