# #1148 managed recorder pilot

**Controlled capture passed. Live source qualification remains on Hold.** The installed AITM Usage candidate at `93ffde2b07ac98d06d92561e8ca1bb3f84bdd71d` recorded and published 29 events across two leaf cycles and an epic to a disposable Git planning origin. [Draft implementation PR](https://github.com/kburson/aitm/pull/1152) · [Independent Grok 4.7 plan acceptance](https://github.com/kburson/aitm/blob/b0da1550841a1884b7ab7da574f04b6a92d2b941/.aitm/stories/011/1151/plan/reviews/2026-12-10-grok-4.7-plan-pass.md).

The test used a real isolated Codex app-server with a scripted loopback model. Primary request notification and reply went through the production recorder API. The client waited for the matching native request-resolution notification before recording resume. A fresh recorder instance read the open request and transferred custody, then replaying the decision did not forward a second reply. Real subprocesses represented local tool, child-worker, CI and reviewer roles. The CI and reviewer subprocesses in the recorder run were stand-ins. Workflow parking, pickup and Done were explicitly driven by the fixture.

| Trial | Observed result |
| --- | --- |
| Two leaves and one epic | 17, 6 and 6 canonical events sealed independently. The epic publication was refused until both exact child artifacts appeared at the selected planning revision. |
| Interrupted forwarding | The durable intent remained pending. The affected cycle could not seal. |
| Simulated lost Git response | A fresh fetch found the exact immutable bytes. Replay created no additional artifact commit. |
| Dropped middle and final bytes | Each reduced bundle was rejected against the separately read producer checkpoint. |
| Original child data corrupted | Independent code review verified the epic refused matching corrupt producer and planning child copies. Exact original child bytes restored publication. |

## Recorded events

- [Leaf 16 exact bundle](story-16-bundle.json) · [separately read producer checkpoint](story-16-producer-checkpoint.json)
- [Leaf 17 exact bundle](story-17-bundle.json) · [separately read producer checkpoint](story-17-producer-checkpoint.json)
- [Epic 18 exact bundle](story-18-bundle.json) · [separately read producer checkpoint](story-18-producer-checkpoint.json)
- [Sanitized relative timeline and fault matrix](managed-capture-results.json)
- [Disposable reproducer](managed-capture-demo.py). Place it with the four #1144 native probe helper files from the [accepted spike](../../1144/retro/findings.md), under the name demo.py. Install the exact AITM Usage wheel and run the script with that environment's Python. The script writes exact sanitized exports under a local evidence directory. Its raw Codex fixture transcript stays local.

## Remaining eligibility

The independent native source spike pinned two distinct witnesses. The installed Core C100 fixture verified its durable journal through Dev, Review and Done. GitHub reported an authenticated exact-head file-check job interval of 21 seconds, and the observer rejected the previous candidate. Neither witness was enrolled prospectively in the same story cycle used for this pilot. [Core and hosted CI receipt](../../1153/plan/provider-observations.json) · [Hosted job](https://github.com/kburson/aitm/actions/runs/48570840067/job/149238103183).

The required next control is a registered client that emits an authoritative installed Core transition and binds a hosted request before dispatch using the same story, cycle, assignment and candidate. It must recover the provider outcome independently and reconcile the sealed inventory. See [#1153](https://github.com/kburson/aitm/issues/1153). Until that control passes, historical Actual and the production calculator remain outside this pilot's qualification.

The [prospectively bound hosted CI trial](../../1153/plan/2026-12-10-hosted-ci-trial.md) subsequently verified that the managed recorder can bind a real hosted run before dispatch and reconcile its observed terminal. The authenticated job concluded success and reported a 252-second native interval. Installed Core lifecycle and this hosted activity still need one common enrolled delivery. [Hosted job](https://github.com/kburson/aitm/actions/runs/48570840067/job/149240538272)

The [same-cycle fixture trial](../../1153/plan/2026-12-10-integrated-core-and-review.md) subsequently bound installed Core Dev and Done, a cold user-request handoff, and a real Grok review to one delivery scope and exact source. The managed capture checkpoint passed. Production remains on Hold until an installed adapter consumes the authenticated provider receipt as part of Core qualification and records the authoritative parked lifecycle.
