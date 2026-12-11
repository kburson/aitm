# #1156 Personal GitHub credential implementation plan

Use the owner's existing GitHub authentication with a GitHub Actions workflow dispatch that returns its run ID. The credential authorizes the API call. A one-time dispatch value binds that call to the enrolled #1148 delivery. This replaces the exclusive-actor and prior-run rerun sections of the earlier hosted-admission plan and requires review on its exact revision before release. Native enrollment, exact candidate verification, timer treatment, and terminal receipt custody still follow the reviewed plan.

## Hosted workflow and transport

- [ ] Add a manual pilot workflow scoped to the repository and reviewed executable inputs. Declare a required one-time dispatch value, include it in the run name, and record it with the exact candidate and workflow evidence. Authenticate the runner result against the pinned workflow and commit. Use a predictable job name for the attempt-specific Jobs and Check Runs validation. Keep the ordinary pull-request merge checks separate.
- [ ] Add the narrow workflow-dispatch method in `tools/ci/github_transport.py` on the existing authenticated transport. Request run details and validate the exact API origin, repository, numerical run ID, and returned run URL. Use the session's local GitHub credential source. Never store the credential in an event or receipt. Test malformed responses, unauthorized dispatch, and a request that reached GitHub but lost its acknowledgment.

## Enrollment and one-time dispatch

- [ ] Extend the installed Core enrollment and existing governed effect claim. Bind the verified store, project, story, cycle, Core workflow and policy, native pickup and assignment, candidate commit and tree, hosted repository and workflow blob, and expected actor. Generate an unpredictable one-time value in the dispatcher and write it privately before dispatch. Publish only its commitment in the durable claim before sending. Only the process that commits the unsent-to-sent transition can call GitHub.
- [ ] After a response, independently query the returned run ID and attempt 1. Require the repository, workflow ID and exact committed definition, dispatch event, run name containing the one-time value, actor, candidate ref and commit, tested tree, and time window to match the claim. Authenticate timing with separate attempt Jobs and Check Runs reads. Reject a later rerun as a substitute for the dispatched attempt.
- [ ] If the response is lost, enumerate authenticated dispatch runs for the exact workflow and candidate. Adopt only one complete match to the same one-time value and all pinned coordinates. Refuse ambiguous duplicates and hold on unavailable, incomplete, or stale provider reads. Recheck uniqueness before qualification. A restarted process can read the retained claim and reconcile, and it cannot send a second request. Test simultaneous callers, missing acknowledgment, an unrelated run from the same personal account, duplicate correlation values, and conflicting workflow or candidate identity.

## Same-delivery proof

- [ ] Complete the native delivery with both parking stages, pickup, a managed input pause and cold handoff, the authenticated hosted result, and Done. Bind the hosted receipt before sign-off and independently re-read it through the exact native CloseReceipt. After Done, publish the reconciled receipt through the governed expected-head operation with the sealed bundle digest and independently read checkpoint. Exercise exact publication replay after a lost acknowledgment.
- [ ] Show the ordered lifecycle and recorder events, exact hosted attempt and job timing, and terminal receipt digests with a common story, cycle, and assignment lineage. Keep production Actual gated on #1148's qualification decision.

## Capability evidence

A durable local intent preceded one authenticated dispatch of the existing read-only dependency verification workflow. GitHub returned HTTP 200 and the exact run ID. Independent readback confirmed attempt 1, the existing personal account, the reviewed trunk revision, and one successful job whose start and completion matched the Check Runs record. This demonstrated token capability and exact run identity ahead of the prospective pilot.

[GitHub Actions run](https://github.com/kburson/aitm/actions/runs/48786783169) · [Probe evidence](2026-12-11-1156-personal-github-dispatch.json).
