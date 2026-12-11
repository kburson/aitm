# Independent review of the first #1158 planning revision

Claude Opus reviewed the design and plan at planning revision `e1ac39ab7d09384077e3bad2ec99268f57654d88` against Core base `129e8c05a4d0e17ddd43b50e3658f85e8c141652`.

Design PASS. Plan FAIL. The plan must explicitly reuse the entire ordinary candidate-step logic, including the rejection of an added forward repair receipt on valid history and the duplicate-path check. The reviewer also requested explicit opt-in from ordinary mutation, proof consumption across an early return, and a separate setup timing observation.

The amended plan keeps the existing `_walk_v1` as the shared validator and calls it on the one candidate row. It names a differential regression case that adds a repair receipt to otherwise valid history through `transact`. Keep this first verdict with its original scope while the amendments undergo re-review.
