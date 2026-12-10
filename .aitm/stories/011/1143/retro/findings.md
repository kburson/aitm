# #1143 historical evidence trace findings

## Verdict

**Supported** for manual production lifecycle recording in the pinned planning corpus. **Inconclusive** for loss of capture directives during compaction as the cause of an individual omission. **Reproduced** a separate artifact-admission failure and a board projection discrepancy. Historical gaps remain acceptable.

## Evidence and sample

The initial trace and ten-case manifest are in the story's [published initial evidence trace](../plan/2026-12-10-initial-evidence-trace.md). They bind planning `8e27cf8a853d243cc500175c11799a72b4a5c2d9`, the 626-item Project 24 export, and the trunk projector at `e7fd060643959d3f86a1784ee579731e20e9ddfd`. The complete canonical journal inventory had 3,127 v0 state-entry events, 581 v0 graduations and no v1 state changes or graduations. Nine sampled journals have a manual-bootstrap Done event. #594 has manual research acceptance and a Done header without an equivalent runtime closure record. No sampled production story supplied an installed-Core event chain. The installed CLI and MCP witnesses cited by #513 and #514 are inherited positive controls for product behavior in separate fixtures.

| Cases | Earliest defensible classification |
| --- | --- |
| #10, #81, #594, #1082 | Qualified partial engagement exists. Unobserved pickup, pause or work intervals cannot be assigned to emission, capture, publication or attribution without independent boundary evidence. |
| #485, #487 | Descendant engagement rolls up, and direct epic activity has no qualified measurement. The initiating cause of the missing direct evidence is unknown. |
| #486 | The planning projector yields 579,248 ms of partial descendant effort. Project 24 has a blank Actual. The divergence sits after successful evidence projection. No failed publication transaction was located in this sample. |
| #513, #514 | The retained timing attachments and Project numbers exist, with manual-bootstrap production Done. Neither journal registers its timing attachment. The attachments encode effort summaries and do not use the registered v1 receipt schema. The legacy dashboard exposes Unknown. |
| #614 | Positive registration and projection control. Its registered receipts produce 824,937 ms, which rounds to the board's 0.2291 h at board precision. |

The authorized Codex delivery record used for #486 and #487 contains two compaction markers before #486's Done and ten before #487's Done. #486 has a blank board Actual and #487 has a populated Partial rollup. The record establishes temporal ordering, while the missing directive or event boundary remains unobservable. Only timestamps, counts and a digest are retained in [the context marker record](context-markers.json).

## Reproduction

The [registration probe](reproduce.py) uses synthetic data in a temporary Git repository. Run it with the trunk projector at the pinned commit on PYTHONPATH.

```sh
PYTHONPATH=/path/to/pinned/trunk python3 reproduce.py
```

The [captured output](reproduction.json) shows that an attachment alone produced no qualified measure, registering the older summary shape produced `invalid-receipt`, and registering an exact valid timing receipt produced the expected 900,000 ms. This proves why the tested admission path can miss an attachment already present in planning. It does not convert historical summaries into complete delivery timelines.

## Handoff to the controlled experiments

- In #1144, use a matched native and manual scenario with an independent event inventory. Verify required events across an explicit context replacement or handoff and include a complete positive control for each arm where available.
- In #1145, include a case where valid bytes are saved but acknowledgement or publication fails. An independent checkpoint must tell an absent source event apart from an omitted retained record.
- In #1148, trace registered timing through the projector and, in an isolated board-equivalent readback, through the final output. Require separate checks for emitted, durable, admitted and projected events. Keep the historical attribution of individual gaps Unknown where the source is absent.
