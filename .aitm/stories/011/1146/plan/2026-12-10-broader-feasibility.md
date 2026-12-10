# Broader Core read-path feasibility

**The standalone installed commands still exceed 150 ms.** These disposable prototypes use exact integration head `dd6999d5846bb04f139e8e021c378cbf46f174ff` and tree `09eadf597f93d2608f4bc5533755fece820b1042`. The fixture is the one-story C49 local-only setup with a warmed exact index, locked non-editable Core installation, Apple M1 Max and macOS 26.6.2. All successful command payloads matched the original after removing the per-invocation UUID. [Raw timings and outcomes](2026-12-10-broader-feasibility.json)

| Route | Unmodified median | Native batch and startup prototype | Plus deferred imports | Primed worker, fresh installed client | Primed worker maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| `show` | 532.7 ms | 304.5 ms | 262.7 ms | 109.2 ms | 273.1 ms |
| `list` | 507.1 ms | 296.4 ms | 259.6 ms | 90.0 ms | 129.3 ms |
| `explain` | 804.3 ms | 419.2 ms | 411.9 ms | 100.5 ms | 130.7 ms |

The batched path used one native object pipe, one native ref snapshot and a native ref check before returning output. It reduced starts to six, compared with 22 for the baseline `show` and 39 for baseline `explain`. It retained the current evaluator and pinned policy outputs on the fixture. The selected-route dispatch and import experiments deferred model construction and nonselected modules. These changes were diagnostic and did not establish complete routing, Git policy or fault equivalence for a source delivery.

The prototype matched the original nonzero response for a symbolic planning ref. When Git advanced the planning ref during the buffered prototype invocation, the final native ref check withheld the response. A new invocation read the new exact commit and complete explanation. The existing warmed evaluator process also read the moved ref on its next request. The worker reused imported code only for the tested path. It built a fresh Git context per request. This was not an isolation, concurrency or worker lifecycle qualification.

The worker and client used a temporary local socket. The timed client was a fresh installed CLI subprocess. The worker's first `explain` took 237.7 ms after its 215.7 ms launch. Ten mixed post-prime samples per route matched the standalone results. `show` exceeded 150 ms twice. A separate run of the loaded evaluator without client startup put medians at 63.7, 64.9 and 70.8 ms. These are measurements of a different readiness condition, not passing evidence for the existing warm-index gate.

## Delivery decision

The tested reductions do not qualify the normal standalone path. The experimental worker suggests a possible next architecture if first-use cost and a ready-worker requirement are explicitly scoped. A source plan would need to define startup and recovery, installation and extension identity, request isolation, stale/moved ref handling, current temporary and committed state, and fallback behavior. It would also need to establish the 150 ms behavior across the declared release corpus and the supported host conditions. An alternative is to keep standalone execution and investigate whether the read and full explain paths can share less of the startup dependency graph while preserving current evidence. Neither route has a passing standalone candidate. The 150 ms, one-second transition, eight-worker laptop unit timing, full guarded suites on every host, and exact release gates remain in force.
