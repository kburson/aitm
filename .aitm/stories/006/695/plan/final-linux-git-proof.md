# Linux native and workflow Git verification

Exact landed trunk commit `a073509eabd9f0c28ee2348daea302d6f3e45832`, tree `7b54b6890597cef0d2321c7d2bd37642e45b12ef`. The
trace ran on a native Linux container filesystem with networking
disabled. It covered collection, setup, the test call, teardown, and
observed descendant processes. The two Git installations independently
passed the positive and failed-execution calibration markers.

- [git version 2.43.0 calibration](final-linux-receipts/calibration-243.json) has SHA-256 `74d86607373ae698e59a62d89c1695957cfa1cf38d88ca95824fed7c74e43cb5`.
- [git version 2.51.2 calibration](final-linux-receipts/calibration-251.json) has SHA-256 `4d4191917899ea7e0f3af27b3775a56b3b11a4184aa01535511157a88abba56b`.

| Approved Linux witness | Git starts | Receipt SHA-256 |
| --- | ---: | --- |
| [G01](final-linux-receipts/G01.json) | 6 | 79761296a0a5c4aa9198b28a1876f84b63fcc2411f43a93fd6c5900f10630a78 |
| [G02](final-linux-receipts/G02.json) | 5 | 4feecc8d0e409db109263bd8c03227083e354c58afe70a596bdd66b7fe23236f |
| [G03](final-linux-receipts/G03.json) | 9 | a44a212544a658dabae4cb8ff6c63dbc12981fa5d5c3d7fe378c7b5e17afaaec |
| [G04](final-linux-receipts/G04.json) | 2 | 84da60d17087ad128e3e5f65519801b28bf46c03b9398c23d9e055185851490c |
| [G05](final-linux-receipts/G05.json) | 5 | 1bd6a878b2d1f47de8fd5c905973d02ff47770b39167342a07d6e9730c607d0e |
| [G06](final-linux-receipts/G06.json) | 7 | f8887a947386da45df5180652a37b227e73eb1c59a5d4798c7c8514e2cff3728 |
| [G07](final-linux-receipts/G07.json) | 7 | b0e7acc527abfa1f934161c40a9196130c528dd4b314bfd44ce1338e73a60b08 |
| [G08](final-linux-receipts/G08.json) | 5 | 43914c8306025c929e9fd9d0aa9f0a20047e3492820c37db3e6a84bda2b28a94 |
| [G09](final-linux-receipts/G09.json) | 6 | ac2099b9d5c86af5deacd0f68d773e0ebce08cb96ddaa3ea4d7c8e9e983cddef |
| [G11](final-linux-receipts/G11.json) | 9 | 47b2745c793ceb49104fc5ebd60fdf966d7596090cdcb80cd00cd1ea9659aa11 |
| [R02](final-linux-receipts/R02.json) | 5 | b8779221f81c5a273913287879b1a1daece97453ce9ad571146289a14b0ba270 |

The 11 witnesses recorded **66 Git starts**, all
below 10 individually. R02 retained the existing calibrated failed
execution marker. The other witnesses recorded zero failed executions.

All **4,985** selected workflow nodes passed. The measured
workflow processes and their descendants recorded **zero Git launches
and zero failed executions**.

| Workflow selection | Nodes | Receipt SHA-256 |
| --- | ---: | --- |
| [core](final-linux-receipts/workflow-core.json) | 1949 | 337da068cc06d6de15e6fbe23c2f990a6eaa454f75045669c855b9de4d2d64bf |
| [usage](final-linux-receipts/workflow-usage.json) | 2203 | 7b432acbad434da79855eb6824db469136b8d7540e1cd0be90f2d660d0dbfb3b |
| [ci](final-linux-receipts/workflow-ci.json) | 746 | e2e8b5f51c1326697f5938c0b7d303f0bcafa8a2b28144640ddc181b048899b1 |
| [board](final-linux-receipts/workflow-board.json) | 43 | c30cb56a15a7ee6604eeda1648a6fda78f1ab2bb91ab0170e770a89a6673f347 |
| [dashboard](final-linux-receipts/workflow-dashboard.json) | 44 | a220afc6a2393a23015f8eaff6eb2b377c0974236067d923df1bfee8df9b31e0 |

This receipt binds Linux results to the exact source above. [The closed C04
receipt](../../694/retro/delivery.md) binds the approved three-host budget
to its own exact source and workflow attempts.
