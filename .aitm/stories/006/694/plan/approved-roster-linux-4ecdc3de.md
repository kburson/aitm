# Approved roster Linux qualification receipts

Trunk `4ecdc3de89e6bd3513c6f03508ea1abcca3490e3`, tree `225ba1fc5a23af2cf92abc92412dcb0e31fd3c21`.
Linux arm64 and SHA-1. Both Git runtimes passed positive calibration.

| Calibration | Git | Starts | Receipt SHA-256 |
| --- | --- | ---: | --- |
| calibration-251 | git version 2.51.2 | 5 | `82c0759017b35b68b2c68dc335aeeabf15b11ec28a0a6fa6b6e7176162d64096` |
| calibration-243 | git version 2.43.0 | 5 | `7dadd3d1b0247be0c7c12803ee83981d87c4b9ac73e57e103bca574d14ef837d` |

| Witness | Starts | Receipt SHA-256 |
| --- | ---: | --- |
| G01 | 6 | `362de9e48a62c5aa694b1994c360a09d964287e71024b3fcd0f16c36a7965045` |
| G02 | 5 | `0b78330896c90debd59fb7fda26c6c0d9f2dcab835bef17b6163004f6c6cf88b` |
| G03 | 9 | `0a6e8149e5d0982d78a72c050e0fa53836adbf6192d36d3d85422852534af4a3` |
| G04 | 2 | `c28f452cc54e7bd67cfdfef5ae1c62e454aef3cc12fea193be37e1a5d6fd8a62` |
| G05 | 5 | `9db3102c4e86f9b9e9f1e6d7197a154e2fbbb007552100eaf1daa64929b78943` |
| G06 | 7 | `2afecc58b7ecdd8b013562492175e0aa563d5a75629a1f19ea9b7753f054bfa7` |
| G07 | 7 | `45c2b56863c06359f3f14f0f3d784ed91c7a35d13c621895e6b49e0186047c73` |
| G08 | 5 | `fe8143174a4c04c5d614e89b634dfc55649351c6601152e2ba261b11f85563aa` |
| G09 | 6 | `e2f2dae612d61b3ba96bf3b2de39c90336cf4a7ca7e957851a7bad46bd3438a9` |
| G11 | 9 | `6cc52ffc09c786333e8e8ee9a6bb000f201396d0432d16126068040903e4795b` |
| R02 | 5 | `34b1be7e5e2c83b0431267a4cdaf2d33051c0a7e57b212a3dad59538d1600935` |

All 11 required Linux witnesses passed at **66 starts**.

| Workflow suite | Tests passed | Starts | Failed execs | Receipt SHA-256 |
| --- | ---: | ---: | ---: | --- |
| core | 1,892 | 0 | 0 | `f2c2dbe2794cdfc20e3e6e87e2a97426c788863ffa35c4f74f7aa89e3c225a9c` |
| usage | 2,187 | 0 | 0 | `22c96aa9b81212d9c023a4c1ad90b8e30a3f5e5ab1b6c780da26d8093e794675` |
| ci | 737 | 0 | 0 | `70c578f820939f680228af4853c46201e90bf9960318aeaf49bed86924af03bb` |
| board | 43 | 0 | 0 | `30dd950124637701e2c49f408017f9095065366e5f9268c6d44df3c29ffa0251` |
| dashboard | 42 | 0 | 0 | `4285ba779ee5fbbc79850f12ec0c0a8fbcfd78da49db5d9bb58dd791d56ccb23` |

Zero Git starts in 4,901 workflow tests, including fixture phases and
descendants. This receipt supplies the Linux lane for the exact native
qualification request. The aggregate requires the matched macOS and
Windows native execution receipts.
