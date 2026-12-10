# #1143 initial evidence trace

The archive and board comparison started after [Grok 4.7 acceptance](../../1141/plan/reviews/2026-12-10-grok-4.7-research-sar.md). This is the first pass, with ten selected cases. The counts describe this pinned planning corpus and the selected cases.

## Inputs

- Planning `8e27cf8a853d243cc500175c11799a72b4a5c2d9`. The journal inventory covers the canonical `.aitm/stories/*/*/events.jsonl` paths at that pin.
- Project 24 returned all 626 items. The private export digest and the sanitized comparison are retained in the [sample manifest](2026-12-10-initial-evidence-trace.json).
- The legacy dashboard projector was run from trunk `e7fd060643959d3f86a1784ee579731e20e9ddfd`. Its Actual is engaged effort. These values are evidence of capture and projection behavior.

## Observations

The planning corpus contained **3,127 v0 state-entry events** and **581 v0 graduations**, with no v1 state-change or graduation events in those story journals. The recent #513 and #514 production Done records specifically identify manual bootstrap and record `runtime_transition: false`. The installed-Core tests cited in their retrospectives exercised separate fixtures. This supports the owner's account of how real delivery was recorded. It leaves the context-compaction explanation open for the prospective comparison.

| Case | Board effort (h) | Legacy dashboard effort (ms) | Earliest finding in this pass |
| --- | ---: | ---: | --- |
| [#10](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/000/10/story.md) | 0.1655 | 595656 | Manual Done. Registered model clips cover some effort. The full delivery and user-pause boundaries remain unverified. |
| [#81](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/000/81/story.md) | 0.015 | 53956 | Manual Done. The later recovery receipt supplies bounded model activity with an explicit coverage gap. |
| [#485](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/004/485/story.md) | 0.1939 | 697888 | Manual epic Done. The dashboard and board carry a partial sum from descendants. No registered direct epic timing observation appeared in its journal. |
| [#486](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/004/486/story.md) | Unknown | 579248 | Manual epic Done. The dashboard can calculate a partial descendant rollup. The board Actual is blank, so the evidence gap here also includes board projection. |
| [#487](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/004/487/story.md) | 0.8739 | 3146151 | Manual epic Done. The dashboard and board carry a partial descendant rollup with no registered direct epic timing observation. |
| [#513](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/005/513/story.md) | 0.83657 | Unknown | Manual production Done. The installed CLI witness qualified a separate fixture. A timing attachment and board value exist, but the legacy dashboard has no qualified Actual for the issue. |
| [#514](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/005/514/story.md) | 0.54195889 | Unknown | Manual production Done. The installed CLI and MCP witness qualified separate fixtures. A timing attachment and board value exist, but the legacy dashboard has no qualified Actual for the issue. |
| [#594](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/005/594/story.md) | 0.0978 | 351974 | Planning-only manual acceptance. Model clips identify some effort. The story header and acceptance record document completion. |
| [#614](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/006/614/story.md) | 0.2291 | 824937 | Manual Done. Positive control for legacy effort projection. The registered timing evidence resolves to 824,937 ms and matches 0.2291 h on the board. |
| [#1082](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/010/1082/story.md) | 0.0697 | 251045 | Manual Done. Retrospective model clips and explicit missing-coverage marker support the partial board value. |

## Disposition for the next pass

- The #614 positive control confirms a legacy registered receipt can reach the board. It carries only measured effort and retains Partial coverage.
- #513 and #514 establish a separate reproducible qualification/registration case. A manually retained measurement reaches a retrospective and the board without a corresponding measure in the dashboard. Trace the exact publication and qualification trigger before attributing the omission to context loss. [#513 timing attachment](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/005/513/attachments/timing/ep21-clock.json) · [#514 timing attachment](https://github.com/kburson/aitm/blob/8e27cf8a853d243cc500175c11799a72b4a5c2d9/.aitm/stories/005/514/attachments/timing/ep21-clock.json)
- #486 exposes a projection gap after the evidence has been retained. The read-only comparison establishes the discrepancy. A specific skipped or failed publication remains to be proved.
- The live installed-Core arm and exact compaction sequence are still unverified. Capture those in the paired fixture. Keep unobservable history as Unknown.
