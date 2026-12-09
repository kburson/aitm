PASS

No material findings. The revised plan closes all six prior defects.

1. Native acceptance is the canonical publication of blob `1752a9966c3af2f86d4264961cd2e1decd644a89`. `ac07d9fcae461faa8c4956abb14ecbba06c5b6c4` is only a fixture checkpoint and does not authorize acceptance. The proof index must show that blob through that publication on the canonical planning branch.

2. Mode selection is single-valued before staging. Exact stopped-reconstruction proof publishes restore-stopped and appends no `ClockChanged`. A complete history that proves no qualifying original managed execution, including diagnostic-only history, publishes rerun and appends one causal `ClockChanged`. Missing, stale, mismatched, or contradictory proof holds with no custody and no clock. Requested mode is rejected.

3. Consumption is only `core.binding.evidence`: one registered claim, frozen candidate bytes and SHA-256 digests, and compare-and-replace. Generic claim/observe paths are not alternate authority.

4. Every successful bind requires the original C42 `SessionEnded`, appends zero retirement events, and holds if that event is absent or inconsistent. A second retirement is never published.

5. Both `core.story.reopen` and `core.binding.evidence` must deny before any journal, ref, receipt, or observation write, and must return the existing planning read-set-changed and snapshot-changed conflicts. Failed paths must leave tracked code, history, lease, and observation bytes unchanged.

6. Hand-off now requires authenticated hosted CI, trusted verification, independent exact source review on the same candidate and synthetic merge, verified landing, signed retrospective, Agent Cost, and the linked PR before integration advances.
