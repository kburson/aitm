# Marker-free Desktop composer control

On December 5, 2026, the owner entered one ordinary composer prompt in the disposable Desktop chat and left the chat idle after the reply. The observed tuple was macOS 26.6.2, Desktop 26.1201.41126, bundled CLI 0.174.0-alpha.17, and retained owner header 0.171.0-alpha.13.2. The observer resolved the exact thread, project and retained file through read-only `thread/read` and recorded the byte boundary before the owner submitted. The longer lab window accommodated the manual handoff after earlier windows expired.

| Event | Live observation |
| --- | --- |
| First ordinary composer start | Detected 13.612 s after readiness. The exact native turn and root matched and the binding was recorded before completion. |
| Exact completed terminal | Detected 21.6 ms after the retained completion timestamp. The observer used native event fields and did not match or log prompt or reply text. |
| Writer readback | Completed 2.538 s after the retained terminal. The completion worker verified the existing writer's actor, exact fetch and push origin, repository permission and protected planning ref. |
| Idle tail | An independent read of the same retained file found no later prompt or turn after the captured terminal. |

The control ran without settling or publishing a receipt. The retained user-message row followed the native start and context rows. This sample establishes ordinary composer attribution but does not establish when Desktop accepted a queued input before its native start. Keep ambiguous queue boundaries out of automatic story assignment until their ordering is qualified.

The earlier [#1042 restart control](../../../010/1042/attachments/2026-12-05-restart-boundaries.md) recovered a retrospectively prepared intent. The revised gate requires a separate start whose original story and attempt were recorded before submit, followed by an actual same-chat restart.

## Restart with a pre-enrolled turn

A separate live run froze the #468 selection and attempt before the owner submitted. The observer recorded the exact native binding at start and left the completed turn unsettled in the private store. The test changed the private selection to #1042 before arming restart.

The restart observer expired after 15 minutes while the original Desktop process was still present. The user later quit and reopened Desktop and returned to the same disposable chat. The new GUI process and its exact successful `thread/resume` were verified from the pinned build's logs. Read-only `thread/read` confirmed the same retained file and file identity. A fresh process recovered the pending turn under #468, produced one complete local receipt, and left the bytes unchanged on exact replay. The retained tail showed no later prompt. This establishes recovery from a genuinely pre-enrolled intent after observer expiry. Automatic detection and settlement within the bounded restart window remain unverified for this run.

## Automatic restart replay

The automatic restart rerun used an isolated database copy carrying the original enrollment, assignment, exact turn binding and later selection. Its local settlement rows were cleared before arming. The original database remained intact. The user fully quit Desktop, then reopened the same disposable chat without a prompt. The detached worker witnessed the original GUI process disappear, a fresh GUI process, and the exact successful same-chat resume.

The observer detected the resume in 319.9 ms and verified one complete local receipt under #468 in 0.946 s after resume. The receipt matched the byte sequence from the earlier manual recovery. A second settlement left the receipt unchanged, and the retained tail still contained no later prompt or turn. This verifies automatic restart recovery on the pinned Desktop build. Protected planning publication remains a separate acceptance check.

## Queue admission boundary

The bundled CLI's generated schema includes `thread/queue/list`. A read-only query for the exact idle disposable thread returned zero queued entries. The separate app-server reported the thread as unloaded on that connection, so its status does not establish the GUI's current activity. The pinned upstream queue tests show that a persisted queue entry can survive a cold read and begin on resume, and that its client message ID is available in the owning connection's user-item notification. A fresh retained start alone therefore cannot establish when a queued input was submitted. A qualified Desktop queue handoff or a demonstrably unambiguous idle boundary is still required before enabling automatic assignment through a re-selection.

[Pinned Codex queue tests](https://github.com/openai/codex/blob/rust-v0.174.0-alpha.17/codex-rs/app-server/tests/suite/v2/thread_queue.rs)

The pinned queue implementation explicitly uses the native `queue` turn trigger for both manual and automatic dispatch. Applying that source-observed route to an otherwise identical start fixture excluded it from the composer observer. This qualifies the route distinction in a fixture. It leaves the ordinary GUI queue and live re-selection ordering for candidate qualification. [Pinned queue dispatch implementation](https://github.com/openai/codex/blob/rust-v0.174.0-alpha.17/codex-rs/ext/queue/src/service.rs#L2222-L2240)

An additional read-only replay placed the readiness boundary immediately after the retained start of the real composer turn. That start lay before the simulated readiness boundary, and only its matching terminal followed it. This provides an in-flight and pre-readiness control without sending another prompt. The replay did not simulate Desktop accepting user input before the runtime writes its start row.

## Live protected planning receipt

The owner submitted one ordinary composer turn from the disposable chat after the candidate observer recorded readiness. The observer bound the native composer turn, froze the single authorized receipt under #468, and the existing writer published it while the chat remained idle. Independent Git and GitHub readback matched the expected receipt bytes and mode `100644` on protected planning in 13.065 seconds after the native terminal. The publication commit changed one path under #468. The exact retained tail showed no later prompt or turn, and repeating the frozen publication left the verified protected tip unchanged.

The receipt SHA-256 is `48950a12a87dbe7b769446451b9e5a90850a8b6c83303eee2518e0d86cf62a2b`. [Protected planning commit](https://github.com/kburson/aitm/commit/79093c1772f6a2117a73c9900d1a7b6c9bc56a64)

## Reviewed candidate follow-up

The independent source reviews requested changes for exact attempt authorization, recovery across worker loss, how re-selection separates starts, and delayed child publication. The next draft candidate adds the closeout intent to normal selection and publish entry points, holds a changed readiness boundary, retains recovery through a same-chat resume while evidence is pending, and freezes delayed authorized child receipts separately. A first protected write checks that the retained chat is idle. The optional watcher can detach without keeping another provider or an OS-specific service installed.

Local qualification exercised the active-attempt authorization through a real isolated Git remote, verified both disjoint-writer receipts through the existing publisher test, and confirmed replay left the tip unchanged. The packaged commands recovered the earlier exact Desktop turn in a private database and settled the real retained supervised child under the original story after re-selection. The detached selection operator resolved the actual authorized Desktop file and reported readiness without a new prompt. Those checks did not run a new live GUI restart or protected publication on this candidate. [Draft PR #1043](https://github.com/kburson/aitm/pull/1043)

The final source follow-up accepted the reporting correction on PR head `7ce1d1a7c54fbded0af3ed8dbf7b46714a5c896a` and tree `0cc0f6eb711fc9c49a0fb9fdb61d2880f1366a54`. Input arriving during publication preserves the verified remote receipt and reports the idle qualification as unverified. The focused regression covered that writer-time case. The current restart parser also matched the previously recorded exact Desktop resume once. A fresh live restart and protected closeout for the revised candidate remain open.

### Exact-candidate CI

The trusted trunk verifier returned `pass` for PR head `7ce1d1a7c54fbded0af3ed8dbf7b46714a5c896a` against base `571cdea564531944003381e51b64573d1c5da4b8`. It verified tested merge commit `6f2ab2e24fa2d658f848ad883f73fe4ba72bd53f`, tree `0cc0f6eb711fc9c49a0fb9fdb61d2880f1366a54`, and the signed CI evidence. The exact head also passed Core CI and Ubuntu effort portability. The local effort package run passed 2,368 tests with one skip. The story stays in Test until a fresh real Desktop restart and the revised protected closeout are witnessed and reviewed. [Verified CI attempt](https://github.com/kburson/aitm/actions/runs/47546537773/attempts/1) · [Core CI](https://github.com/kburson/aitm/actions/runs/47546537729) · [Effort portability](https://github.com/kburson/aitm/actions/runs/47546537691)

## Final candidate restart to protected closeout

Candidate `7ce1d1a7c54fbded0af3ed8dbf7b46714a5c896a` enrolled one ordinary composer attempt from the normal selection operator. The active turn was explicitly authorized using the normal publish command and its exact attempt. The original worker was stopped before settlement. The pre-restart checkpoint held the binding and authorized writer with zero usage receipts.

The owner quit Desktop and reopened the same disposable chat. The detached release-candidate restart operator matched a successful resume for that chat and automatically recovered the original #468 turn. It confirmed the protected write 7.865 seconds after resume. There was no subsequent prompt or turn in the disposable chat. Independent Git and GitHub readback matched the expected bytes and file mode `100644`. The publication changed one path, created one receipt, and exact frozen replay left the protected tip unchanged.

Receipt SHA-256 `072f305e194b678b224022d632103af8a882a4ca386f2b14dba1d3a284bd2a3a`. [Protected planning receipt commit](https://github.com/kburson/aitm/commit/874dd5239c43c2c79d621e104eb622cbfc1ba432) · [Delivery candidate](https://github.com/kburson/aitm/pull/1043)

An independent Codex reviewer passed this single ordinary composer restart and closeout witness. The reviewer checked ancestry, the exact receipt bytes at protected planning, its mode, and the single changed path. The broader candidate qualification still needs a fresh supervised child, live re-selection and ambiguous queue handling, the forwarded leg, and a disjoint writer control on protected planning. The registered merge-review tool continues to report its primary registration unavailable.

## Candidate forwarded replay and disjoint writer controls

The exact delivery candidate reread the previously witnessed real forwarded turn and reproduced the same sanitized receipt bytes. The existing writer found the earlier forwarded receipt on the current protected ref and returned the existing tip. No new dispatch was required. [Original live forwarded publication](2026-12-05-idle-forwarded-publication.md)

The ordinary composer cohort was also replayed after a separate planning writer advanced the protected branch. The original publication commit remained an ancestor, the retry returned the advanced tip, and a fresh remote read confirmed that the retry did not create a commit. The exact-candidate concurrent writer fixture separately exercised competing disjoint receipts against an isolated Git remote and preserved both receipts. These tests cover the advanced protected replay and the concurrent writer conflict independently.

## Fresh supervised child and replacement CI

A fresh ordinary Desktop owner turn was bound under #468. The supervisor pre-enrolled the one direct child before the native dispatch and changed the selected story to #1042. The real owner and child still settled under #468. The child used the observed `0.174.0-alpha.17` Desktop format and returned complete usage. Replaying the child left its local receipt unchanged. No protected write was authorized for this isolated child test.

Replacement candidate `942aed8e6f24d4be6a2f57e0e24e98545ce41d49` separately resolved and replayed the same real owner and child files, retained original-story attribution and matched the complete token count. The legacy export omitted the managed receipt as intended.

The trusted verifier accepted the exact replacement head, trunk base `571cdea564531944003381e51b64573d1c5da4b8`, and tested merge `b30f025041f6859a0bfe1fccf2de2e71d94288b7` at tree `f0c6f6217bba88770efec737d0c8c8a2bbc7389b`. All hosted checks passed. The exact-head formal re-review and live Desktop queue qualification were then started. [Verified CI attempt](https://github.com/kburson/aitm/actions/runs/47587897084/attempts/1)

## Live Desktop queue and reviewed delivery candidate

On exact head `942aed8e6f24d4be6a2f57e0e24e98545ce41d49`, the ordinary composer attempt bound under #468. While it ran, selection changed to #1042 and the next observer recorded readiness. Desktop queued the second input and launched it with the native `queue` trigger. The observer left that turn unbound and produced zero queued-turn receipts. The first attempt kept its original #468 assignment and produced one local receipt. This qualification used a disposable private store and did not authorize protected publication.

The independent exact-head review passed the source and all three formally requested corrections. The verified GitHub test tree is `f0c6f6217bba88770efec737d0c8c8a2bbc7389b`. Native delivery admission reported no hold or evidence warning. [Independent review](delivery/2026-12-05-pr-1043-source-review.md) · [Verified CI](https://github.com/kburson/aitm/actions/runs/47587897084/attempts/1)
