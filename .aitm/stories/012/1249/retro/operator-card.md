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
