# Linux Git preflight at the 99-row checkpoint

Observed exact trunk `708142d43ed92a4d505d085ba1c1eef49c116691`, tree `eb9716d17cab872fab550826333562f73167d1c9`, on a network-disabled
Linux ARM64 container with a native Linux filesystem copy. Both Git
binaries passed positive calibration. This is an interim Linux
checkpoint. The complete three-host qualification remains recorded
in [C04 delivery evidence](../../694/retro/delivery.md).

Early bind-mounted attempts were unqualified because the observer
could not complete all process checks. The native filesystem retry
completed every named witness and every workflow group. Only complete
native filesystem receipts are counted here.

| Calibration | Runtime | Starts | Receipt SHA-256 |
| --- | --- | ---: | --- |
| calibration-251 | git version 2.51.2 | 5 | `9a90cf8e37b281a3206875c9a98558a4f41d3d4ef94a9cc80c76836e6753ae2c` |
| calibration-243 | git version 2.43.0 | 5 | `0078d05f745fa96ac045044f9eea049eb3e12f2a4fd500594d36d35ca874b844` |

| Linux witness | Runtime | Starts | Receipt SHA-256 |
| --- | --- | ---: | --- |
| G01 | git version 2.51.2 | 6 | `0f23a5e310d32ce7563cd8d6cdacbf124d8ef53859489994984d1431064c36c5` |
| G02 | git version 2.51.2 | 5 | `d8961fb4cd77d41a9b4616007722a0d1b6192c161562d7566c05b3680a74873b` |
| G03 | git version 2.51.2 | 9 | `22564dc4a5e2ac8048025eacf62a2c012c804d01e9d3e1ac1359c7391e35d6e0` |
| G04 | git version 2.51.2 | 2 | `bceea6b66fa66ea98716204f4d7a57adf34e176cfcd96ddd3d81f88f4ee55ccf` |
| G05 | git version 2.51.2 | 5 | `182817119485cc3ff5ec68d9f88d16e5daa48d8c7adc7ea65be8f1f7064caa65` |
| G06 | git version 2.51.2 | 7 | `5098946aba7df04d38bb20edbadee550b72bdfbb9fc70b3ec93c68ac1737755b` |
| G07 | git version 2.51.2 | 7 | `bdfe2827dabca04520a3a7207b0e405540ee93291308161028ede2e0befcf1b1` |
| G08 | git version 2.51.2 | 5 | `92cfdd3c0e83c0bac9a9b0511f27b5087e50a41daa70d76462f04898f0cf46d3` |
| G09 | git version 2.43.0 | 6 | `b88c8f2974e6c423ea4d15e0446784945d377724e4f3708adfceedac3384a434` |
| G11 | git version 2.51.2 | 9 | `1fe1577d6925db5d4861b9c015d0eec187715fbc69673c5978d328b504eeb54a` |
| R02 | git version 2.43.0 | 5 | `9835cd32f13c73ba29f05b1f129d5af5b4be729518e8c30279eb236e8d9ad873` |

All 11 named Linux witnesses passed at 66 Git starts, each below 10.

| Workflow group | Tests | Git starts | Failed execs | Receipt SHA-256 |
| --- | ---: | ---: | ---: | --- |
| core | 1,915 | 0 | 0 | `75b3dbd0c5da5ada7312887583ee1b8b18e074c3f8fb4fbef8ba32d7a2ce677d` |
| usage | 2,193 | 0 | 0 | `a4c99819cb892f43786f0fe39bf5e60e7431a04050424649a9d168d0ad2aa591` |
| ci | 741 | 0 | 0 | `e2ed5662761d3c56e0f79a80ebda9cc6ac00aa4611c90e89645feed9ef2ecccf` |
| board | 43 | 0 | 0 | `58f29a9b45981aa1ccb88751303f702473872308ec8b3b881cb589eb7f1309b4` |
| dashboard | 42 | 0 | 0 | `4b962a817e72e2ff7e43ee8fbae87485e049d382d52a0608d03fcfbef3634d62` |

The observer covered collection, fixture setup, calls, teardown and
descendant processes. Total: 4,934 workflow tests with zero starts
and zero failed execs.
