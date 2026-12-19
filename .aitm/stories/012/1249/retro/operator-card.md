# #1249 operator card

Trunk `f4c112179`. Candidate `67b44d1dd` stays unmerged. This card is the recovery rule for the fresh disposable pilot. It does not authorize a live window, a production cutover, or a migration of the planning history.

## Issuance

Dispatch only through Core `dispatch_or_observe`.

- A lost reply after an accepted create is recovered by observation. Do not create again.
- An empty inventory is not absence. Leave the claim unresolved.
- A second send is allowed only after a fenced absence: the prior sender is stopped and the provider proves the issue was not created.
- A direct issuer call is not the product path. It can duplicate an issue because it bypasses the claim.

Trunk evidence: `test_lost_reply_is_adopted_once_by_another_worker` and `test_only_fenced_absence_authorizes_next_dispatch_generation`.

## Graduation

A retained local graduation and an empty `resume_external` do not prove the GitHub board was updated.

- Credit a GitHub graduation only after an explicit board readback of the pending-owner write, the status write, and the final-owner write.
- `core.closeout.verify-readback` is that check on the pilot.
- A local `project_latest` receipt clears pending for a local backlog only. Do not copy that receipt onto a GitHub identity.

Trunk evidence: `finalize_external_identity` returns "Verified the retained graduation" from the local identity record. `test_shared_graduation_recovers_lost_reply_and_projects_once` clears pending only after a local projection record is written.

## Pilot boundary

Use a new private repository whose stories are created through Core. Do not cut over the 765-story planning history. Do not load the candidate archive, issuer, or pickup changes.

Keep #1243–#1249 on the manual closeout route. Sign #1249 from pilot evidence, then close #1243 manually. No native history for those seven issues.

Stop on drift, an uncertain claim, a missing readback, or any use of the candidate tree.

## Host fixture · 2026-12-19

Private repository `kburson/aitm-m2-524-q1249`, project 27 `PVT_kwHOABCEY84BwdYI`. A coordinator called the installed `Host`, `Backlog` and `Projector`. `host.check` matched all six fields.

- Epic issue 1 and leaf issue 2. The first create returned uncertain. The next `create_or_reconcile` on the same claim returned those same two issues and did not create another.
- A pre-claimed third operation created no issue.
- The parent edge from 2 to 1 completed.
- Projection of leaf 2 wrote three claimed fields and read back Status `Done` plus one owner revision. The replay returned completed and added no fourth field claim.

`GitHub.publish` and `GitHub.perform_managed` still return unsupported. The managed reason is `M3 authority unavailable (#1176)`. This fixture does not sign #1249 or close #1243.
