# Linux preflight of the locally combined C05 changes

Exact local projected source `5a3ce03c505cb21e2a10c871fe460f92eefc26a3`, tree `73ea6583fced678deb4876a012635a99d0445537`.
This preflight exercised the combined candidate sequence and draft guard
retirement with the fixed original G08 selector. The candidate sequence
will still run its per-story exact acceptance, followed by a final check
against the actual landed source. The projection is local evidence only.

The preflight ran on Linux aarch64 using a native container filesystem,
with networking disabled and simulated Git transport fixtures bound to
the disposable repository. Both calibrated Git installations observed
descendant execution and the negative exec marker.

- git version 2.43.0 calibration receipt `1805cb11ecdde660df0c3721843e938b62c0827b540d57ee84c3727f32182ff1`.
- git version 2.51.2 calibration receipt `3ed36fc3169a453f79e5a392ab7f6be3041bca6b5cec80201ed651498adfdcca`.

| Approved Linux witness | Git starts | Receipt SHA-256 |
| --- | ---: | --- |
| G01 | 6 | a56ddd8b03db01fb9d1474f38036b5b638d3f36d34b2b01563ee8eb298ea002b |
| G02 | 5 | d120b99a021863483747d952dadc432ae396e0617712a499b644a6c8d52ad8a8 |
| G03 | 9 | f7fa6b2c0f44575a9774a701e1efbf129f90e15bf85813bd2a8aee727ee2206f |
| G04 | 2 | d45fc147ea370d6f833e9c4beaa739569eb84d970762df38637c3230614855e8 |
| G05 | 5 | 9b5dff524d33fc74cf2c3bcccbad02eca2b77bdb0971201c5e48e59e1f2ec4c1 |
| G06 | 7 | 97a11a0814688c74b56a50e1acf3558b14722711d95af46704a1f3acce35cdd3 |
| G07 | 7 | 793f93f988c1c1cbf88fe8402b1cc84d0d4fae0ced2e17cbb9c9d0a535948e1e |
| G08 | 5 | f60ecb05bc762c80203710269b938c422e7a9beefd13bef1c8efc2bd8ec10fe6 |
| G09 | 6 | e1ccb63a1c9c3c64f418c1d45a2d1f6d611c1cdee6827d8c50cb31759a83fda6 |
| G11 | 9 | efb0b03067476ca4c84e8d95fcdf188bc017290843b7e70e82fbafb6b36030f1 |
| R02 | 5 | 78dd8ca550ccea1c28a44e7c16629066631c36d9417915d5807874571286fa59 |

Linux recorded **66 Git starts**. All 11 approved witnesses were below
10 starts. R02 retained the one known failed exec observed by the
existing relative-hook calibration. Its five Git starts all occurred in
the call phase. The other witness receipts recorded zero failed execs.

All **4,985** selected workflow nodes passed. The five
observations recorded zero Git starts and zero failed execs through
collection, setup, test call, teardown and measured descendants.

| Workflow selection | Nodes | Receipt SHA-256 |
| --- | ---: | --- |
| core | 1949 | fb86c4f07e24372174ae916ed801e60334356b0c4fb07846459a8e7c3d980c38 |
| usage | 2203 | 0f80c7212e5f542deab513255c3def25c840ecf293797b4adddc007d3d954549 |
| ci | 746 | 4f5c9468f5f7ea1e1c661d99ef05adb4d95bdba91d78357997eccf0f631a110a |
| board | 43 | 1e1f7114efe6e62f293ace11c87f63adcf8df6c62985a23aec076384462b0d88 |
| dashboard | 44 | 99ad8416a6d598d47966f4b2fa2556b129957b5a4b2159d0572511c1668d4165 |

The earlier projected run failed G08 when newly added dashboard tests
entered its existing file selector. The dashboard planning tests now
have their own module, and the exact old selector again recorded five
Git starts. MacOS and Windows receipts from any other source are
outside this Linux provenance.
