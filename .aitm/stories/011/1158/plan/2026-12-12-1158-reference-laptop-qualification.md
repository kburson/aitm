# #1158 reference-laptop qualification

The exact candidate for [PR #1160](https://github.com/kburson/aitm/pull/1160) passed the accepted C52 reference-laptop fixture after #1141 closed. Both invocations completed successfully. The five transition evaluation-plus-commit values were 518.5, 467.1, 501.8, 476.1, 457.4 ms. All warm-read medians remained within their accepted limits.

Each of the five measured eight-worker runs exercised all 4,260 guarded unit tests. The median was 7.769 seconds and the slowest run was 7.986 seconds. The separate complete setup run took 6.910 seconds. The operator observed no native validation holds, infrastructure warnings, or queued requests at planning `21eb5342f1902a6024c8c8f8e642b526654647e3`. [Exact timings and worker receipt hashes](2026-12-12-1158-reference-laptop-qualification.json)
