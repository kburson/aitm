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

## Independent G11 lower bound on the installed Apple Git profile

The hosted Linux #781 receipt splits the fifteen starts into eight for success and seven for stale rejection and authoritative readback. The G11 witness and Git adapter source remained byte-identical through trunk `8f9660850e00c44b30b9c7358117c5e64f036921`. [Hosted calibrated evidence](https://github.com/kburson/aitm/actions/runs/47063111426)

Apple Git 2.54.0 observed twelve starts with one fixture and literal routes, including a receiver with the winning object already loose or advertised. Packed receive and no-thin diagnostics also measured twelve. Even if the two fixture starts and named route lookup could be eliminated, the ten call starts remain:

| Operation | Git starts |
| --- | ---: |
| Actual successful update, including receive-pack and its native helpers | 6 |
| Rejected stale update of the same ref | 2 |
| Separate authoritative readback after rejection | 2 |

The existing production transport and tested native host exceed the strict fewer-than-ten limit. A qualifying redesign must preserve the actual update, stale rejection of the same ref and post-rejection authoritative readback. The budget, complete macOS observer and combined-lane qualification remain open.

## G03 delivered

[#802](https://github.com/kburson/aitm/issues/802) passed on calibrated Linux using Git 2.56.1 and preserved both named native witnesses. The accepted and landed tree `68458175c0a50bcdace5e8439b52cf70144e51fc` records nine starts across two setup and seven call starts. Three call starts are native Git descendants. G11 kept its fifteen starts in the same four-node receipt. The matching trunk merge `cc76d1de285e24a383e44d1132ff14b0ca4723e3` passed trunk CI. G11, aggregate accounting and full macOS observation remain open. [Calibrated candidate Core run](https://github.com/kburson/aitm/actions/runs/47071815597) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47072650759)
