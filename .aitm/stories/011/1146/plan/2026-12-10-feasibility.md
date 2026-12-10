# Installed read-path feasibility checkpoint

**FAIL.** The [independently reviewed checkpoint](reviews/2026-12-10-feasibility-jit.md) required five consecutive complete installed `show`, `list`, and `explain` commands per route at or below 135 ms. The optimized diagnostic missed on every invocation. [Exact source and all samples](2026-12-10-feasibility.json)

| Route | Unmodified median | Selected route and deferred model builds | With per-invocation immutable Git reuse | Best combined sample |
| --- | ---: | ---: | ---: | ---: |
| `show` | 458.8 ms | 414.3 ms | 397.6 ms | 368.7 ms |
| `list` | 447.4 ms | 423.1 ms | 423.0 ms | 366.0 ms |
| `explain` | 754.5 ms | 701.1 ms | 570.0 ms | 554.0 ms |

Archived the exact integration head and installed Core non-editably with the locked toolchain. Initialized the existing C49 local-only fixture with one authored story and a rebuilt index. Ran five fresh CLI subprocesses per measurement with no exclusions. The temporary diagnostic constructed only the selected fixed route, deferred Pydantic model builds, and reused successful identical Git results within each invocation for immutable object queries and repeated repository coordinates. Mutable ref observations always executed through native Git. Every successful command returned the control's JSON and exit status apart from its invocation UUID. This was a one-story technical feasibility check. It did not qualify failure paths, other host profiles, release-corpus timing, or the temporary instrumentation as a product design.

The best `explain` sample still needs a 404 ms reduction to meet the final 150 ms budget. The [previous attribution](../../../000/68/plan/2026-12-10-baseline.md#follow-up-attribution) also found a 398.5 ms median when Git process time was removed diagnostically with the existing startup path. A credible next scope must address both policy and object-read orchestration and Python CLI/model initialization. Substituting a cached freshness answer for the full explanation violates the accepted behavior.

Keep #1146 and #491 in Planning. #68, #69, #70, #71 and #72 remain gated. No product source or release operation was changed. The owner-approved eight-worker laptop suite gate remains part of the plan.
