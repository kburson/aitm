I'll review the measured-read plan against the owner's ceilings and recompute every trial holdout p95 from the samples given.

**PASS.** The measured-read acceptance bar and the one-PR source plan are feasible for implementation. This review does not require CI.

Each trial holdout is 20 sorted samples. The nearest-rank p95 is the 19th. The median is the mean of the 10th and 11th. Both binding ceilings hold on every command. Targets stay non-binding guides, and each holdout median is also under its target.

| Command | Holdout median | Must beat | 19th (p95) | p95 cap |
| --- | ---: | ---: | ---: | ---: |
| show | 367.414 | 453.616 | 436.896 | 534.578 |
| list | 371.825 | 459.799 | 403.046 | 692.524 |
| backlog explain | 541.593 | 739.185 | 574.206 | 821.222 |
| bound dev explain | 822.451 | 1221.167 | 912.320 | 1372.109 |

Every holdout point is also under its p95 cap. The show summary field `4` is four holdout points above the trial population tail 417.929 ms. The largest is 467.640 ms, still under 534.578 ms.

The owner’s December 14 replacement of the 135 ms checkpoint, and of the old 150 ms goal, is explicit. Core M1 gates stay as they are. The source plan is one PR onto `ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21`: split immutable directive and slot imports, defer mutation imports in `cli/explanation.py` and `index/build.py`, keep the normal parser and native ref checks, and reuse only successful immutable full-object reads and successful spelling checks inside one read repository per non-refresh show, list, and explain. Live observations, misses, fallback, fences, injection, directives, and guards stay. No worker, new Git parser, persistent cache, or gate change. Tests are ordered as isolated reuse, mutation isolation, misses, live reads, and startup, then guarded Core, wheel parity, and fault checks. Authenticated CI, a trusted verifier, and merge checks remain later gates. Private artifacts stay local.
