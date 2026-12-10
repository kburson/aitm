# #1148 prospective capture pilot readiness

**Verdict · Hold.** The pilot started after the [independent Grok 4.7 findings acceptance](https://github.com/kburson/aitm/blob/0b65deea73c7c674360867e2cfd2f0c590fa1da8/.aitm/stories/011/1141/plan/reviews/2026-12-10-grok-4.7-findings-acceptance.md). The first readiness check found no available enrolled live producer that can bind native user requests and replies to a story, attempt and assignment, record those boundaries durably before acknowledgement or resume, and hand request custody to a successor. The accepted plan calls for stopping at this boundary. See the [sanitized readiness receipt](2026-12-10-pilot-readiness.json).

## Controls observed after pickup

- A fresh disposable run of the [native probe](../../1144/retro/native-probe.py) observed 16 app-server turns and four requests with matching resolution, including completed and canceled structured input. A separate local command completed during the open input. CI was supplied by the local stand-in. The script used an isolated Codex 0.174.0-alpha.17 app server and loopback Responses fixture.
- The [durability experiment](../../1145/retro/experiment.py) replayed all 26 observations byte for byte. The independent source checkpoint detected a missing tail despite a valid retained hash prefix. Replay of the original bytes recovered the export.
- The pinned installed wheel exposed the managed workflow command. Independent readback of the separate C100 fixture's durable planning journal found one attempt start, one clock change and transitions dev, review, dev. This is a control for installed Core journal output inside that fixture.

## Missing authority and resumption criteria

The pilot environment exposed no enrolled adapter connecting the native request and resolution transport to the durable story and assignment protocol. A scoped source check of Core, Usage and the dashboard found no native transport binding. Draft #1142 exposed capture validation and its documentation and tests. The lookup and the available installation describe this pilot environment. They do not establish absence in other deployments.

The new leaf and epic exercise stopped before enrolling a live producer. Backlog and Ready for Planning timing, a cold handoff, same-story hosted CI or reviewer timing, authoritative Done and faulted publication therefore remain unqualified as an integrated run. Fixture recovery and fixture timing supply controls for that run. Resume once an enrollable live producer emits the scoped request, matched reply and transfer before acknowledgement, exposes an independent terminal checkpoint, and can be exercised with installed lifecycle pickup and Done and an independently scoped hosted activity. Keep the calculator and production Actual cutover gated on a separate qualification outcome.
