# Git file-transport optimization measurements

The exact #781 hosted Linux candidate used the calibrated #782 observer, selected Git 2.56.1, and measured 29 starts, with eight fixture setup, 21 call, and ten descendant starts. The four native nodes measured G03 7+7 and G11 8+7. The unchanged thresholds still require fewer than ten starts for each named witness. [Hosted result](https://github.com/kburson/aitm/actions/runs/47063111426)

| Local Apple Git 2.54.0 diagnostic | Starts |
| --- | ---: |
| One shared fixture, full winner transfer, stale lease, and exact readback | 13 |
| Same fixture, winner already present on receiver | 13 |
| One shared fixture, observe through configured named route, private fetch | 12 |
| One shared fixture, literal verified endpoint readback, private fetch | 9 |

These are disposable local Trace2 diagnostics. The literal-endpoint trial saves three launches by omitting native configured-route and ref validation for that trial. It cannot replace the current combined proof unless the required named-route assertions have a separate equivalent native path. Seeding the winning object on the receiver did not remove the actual pack-related processes. Better fixture sharing alone leaves the leased-push proof over its limit. No threshold or production behavior changed.

[Targeted macOS observer probe](apple-observer-probe.md).
