## sar

Claude Sonnet 5.5 input SHA256 86292aaee19619d266a714f8878400694450d1a29a74d17e5877aa006a49bafe

[22:17:32]
**Overall: FAIL.** H5 and H3b pass. The other nine stories have blockers.

**H1: FAIL**
- `observe_issue` returns bare `pending` for denied, scope-mismatch and throttled. That contradicts the final rulings: plain forbidden is an authorization refusal, and throttled carries retry advice.
- `_valid`, `_find` and `issue` index host rows without guards. A malformed row raises a raw `KeyError` or `TypeError` out of `observe_issue` and `create_or_reconcile`. `evidence.py` already handles this correctly. Backlog and project do not.
- PR exclusion is untested. A PR row carrying the marker is not filtered out of the list stage, so it surfaces as `unsupported`.

**H2: FAIL**
- `edge()` re-raises `Unavailable` on throttle. It should return pending with retry advice, not leak a provider-internal exception.
- It has the same raw-exception exposure on malformed rows.
- There is no cross-repository refusal test. There is no test that a competing parent blocks removal, as opposed to only blocking addition.

**H3: FAIL**
- `Metric.number()` raises `ValueError`, and `_read` raises `KeyError`. `Projector.__call__` catches only `Unavailable`. Invalid metrics and malformed GraphQL escape `project_latest` instead of becoming a refusal or `failed`.
- The claim key `field:{action}:{i}` omits the plan revision. If supersession reuses an ActionKey, a re-plan collides with a consumed claim and sticks at `pending`. Bind the revision into the key.
- Status handling for ambiguous or duplicate options, throttling and partial item values has no test.

**H3b: PASS**
- Four-place half-even rounding, complete-only Cost, staged coverage, lost reply and supersession are all tested or live-proven.
- Confirm that `Unknown` is the agreed #181 C05 disposition for "unavailable". The code has no separate unavailable value.

**H4: FAIL**
- The repository check lumps private, archived, id and name failures into one `scope-mismatch`. A field mismatch does not say which field is missing or mistyped. That is not "actionable missing cases".
- Missing field, wrong `dataType`, public or closed Project, `viewerCanUpdate` false and `hasNextPage` are untested.
- A 403 with `x-ratelimit-remaining=0` and no reset header invents a 60 s delay. That is not timing evidence. Use pending with no deadline, or refuse.
- Nothing discovers or binds identities by name. If the coordinator is meant to do that, state it. Otherwise the Project name and owner pin the gate requires are missing.

**H5: PASS**
- Mapping is read-only. It always returns `manual` and never a false applied status. The live 403 gives `manual`.

**H6: FAIL**
- Role, incarnation and operation are never checked against host readback. `Binding.marker` is an arbitrary coordinator pin. The proposed draft body is `<!-- aitm.github/{key} -->`. Nothing ties the two together.
- `draft()` takes no request, so it is not bound to the ManagedRequest's head, base or operation.
- Duplicate refusal via `len(pulls)==1` is good, but the incarnation binding is required.

**H7: FAIL**
- `_successful` raises `check-not-successful` for in-progress or queued checks. `_observe` maps that to `rejected`, which is terminal. Pending and missing-not-yet-created checks need a non-terminal disposition for later reads.
- `fetch_candidate` catches everything, including forbidden and foreign-scope errors, and returns `pending`. That contradicts the forbidden-is-refusal ruling, and it drops the retry delay.

**H8: FAIL**
- There is no uncertain-response observation. `observe_ordered` and `qualify_ordered` return `None`, so push, readiness and retarget have no post-state matching.
- Refusal tests cover only held and incarnation. These branches are untested:
  - protected branch
  - head equal to the default branch
  - foreign repository
  - `fast_forward` mismatch
  - readiness state mismatch
  - retarget destination checks

**H9: FAIL**
- `_observe` never compares the target to the repository default branch, and H5's `default_branch` is unused. "Validate default-target" is unmet.
- There is no test of target-tip drift after the merge.
- The two-parent rule, parent order and tree check are good.

**H10: FAIL**
- `retired()` trusts a caller-built `Removal(absent=True)` and a caller-supplied `closed`. Nothing derives absence from a host readback, such as a ref 404 versus other errors or a PR closed-not-merged check.
- There is no recover path and no evidence-preservation path.
- Refusal tests for `perform_managed`, `publish` and `observe_ordered` are missing. `dispatch_ordered` raises a raw `Unavailable` across the Core boundary.

**H11: FAIL (proof incomplete)**
- Only one wheel build is shown, with no sha256. There is no second independent build.
- No Core-alone or selective-enablement run is shown. Enabled-but-unbound factories raise `RuntimeError`. Show that Core and doctor surface a structured disposition, not an unhandled exception.
- `verify_receipt` now defaults to `expected_version="0.2.0"`. Only the digest test was edited. Add a test that a 0.1.0 receipt verifies with `expected_version="0.1.0"`, fails by default, and that other versions are refused. This protects the unchanged #525 receipt.
- The live H1 to H3 and H7 to H9 readbacks look consistent. H11 also depends on H10, which is blocked.

**Reopen:** H1, H2, H3, H4, H6, H7, H8, H9, H10, then redo H11 on the final composed wheel.

Cached input 9471 new input 41528 output 27187

## sar2

Claude Sonnet 5.5 input SHA256 e1626fca8ff0260aa7fb71d8c90331d9e0cf06ccff1cc64a6c2676841519dd17

[22:22:37]
# SAR verdict: **PASS**

I checked each finding from the first SAR against the revised tree. I found no material blockers. This verdict covers the supplied tree and logs only. Live requalification is out of scope here and goes to XPR.

| Story | Verdict | Basis |
|---|---|---|
| H1 | PASS | `observe_issue` now splits denied (unsupported) from throttled (pending with delay). Malformed rows are caught by `INVALID`. PR rows are refused. Only one create is sent after a lost reply, and a missing marker stays uncertain. |
| H2 | PASS | `EdgeResult` carries `retry_after`. Cross-repo scope is refused, and a competing parent returns `conflict` on both add and remove. Both parent routes are probed. Malformed rows return `unsupported`. |
| H3 | PASS | `Projector` catches `ValueError` and `KeyError`. The claim key binds the owner revision (action and edits), which fixes the supersession collision. Ambiguous status, partial item, throttle, stale plan and manual divergence are all tested. |
| H3b | PASS | Four-place half-even rounding, complete-only Cost, staged coverage and supersession are tested. The live proof matches. The README documents `Unknown` as unavailable Cost. |
| H4 | PASS | Reasons are now distinct for repository id, name, public and archived, and `field-mismatch-<name>` names the field. Missing, type, partial and duplicate fields are tested. A 403 with no reset header now yields throttled with no invented delay. The README states the coordinator does the discovery and pinning. |
| H5 | PASS | It is read-only and always `manual`. It never reports applied. |
| H6 | PASS | The draft body marker is derived from a key that binds attempt, role, incarnation and operation. `recover` and `_pull` check exact head repo, head and base, and require exactly one PR. |
| H7 | PASS | Queued and missing checks now return `check-pending`, which maps to non-terminal `pending`. Cancelled, skipped, neutral and `action_required` get no credit. The tested tree is bound through merge parents, the workflow digest, the job log and the app ID. |
| H8 | PASS | `broker.recover` is read-only and checks the post-state for push, refresh, readiness and retarget. Refusals for protected, default-branch, `fast_forward`, foreign-repo, readiness and retarget cases are tested. Core dispatch stays explicitly unavailable: `qualify_ordered` and `observe_ordered` return `None` and `dispatch_ordered` raises `Unavailable`. The README states that separation. |
| H9 | PASS | The default target is checked (`wrong-default`). Two parents in exact order, tree and tip drift are tested. Every merge method is refused in the proposal. |
| H10 | PASS | `recover` builds `Removal` from the matching-refs readback and the PR state (closed, not merged). Ref still present, merged and foreign cases hold. Admission refusals for `perform_managed`, `publish` and `observe_ordered` are tested. |
| H11 | PASS for SAR | Two builds give identical sha256 `bb7013c5…`. Core alone passed, 66 tests pass on the installed wheel, and selective enablement and `host-unbound` are covered. The `expected_version` matrix is now tested, and the pinned 0.1.0 receipt digest is unchanged. |

## Carry-forward items (not blockers)
1. **H11, wheel provenance:** the log shows "1 file reformatted" in the `/tmp` copy before the build. Confirm that change is in `ed26add` and that `bb7013c5…` was built from that exact tree.
2. **H11, live proof:** the supplied live proof is from the first run and isn't bound to `bb7013c5…`. XPR must rebind the requalified proof to that wheel digest. It must also compare the fixture shapes against the real readbacks.
3. **H4:** `project-unavailable` still covers title, id, public, closed and `viewerCanUpdate`. Splitting `viewerCanUpdate` out would help the coordinator's write-access proof.
4. **H6:** `recover` has no duplicate-PR or foreign-head test. The shared `_pull` path does have them.
5. **H7:** `_observe` doesn't catch `AttributeError`, for example when workflow `content` is not a string.
6. **H10:** `protected` is a trusted fixture input, because H5 can only report `manual`. State this in the closure notes.
7. **H10:** admission refusal is tested by calling the provider directly. If the installed Core dispatcher is reachable, exercise it there too.

Cached input 21307 new input 50481 output 17873

## xpr

Claude Sonnet 5.5 input SHA256 ebd81873dee3776344b7bcabac1f420b0dd4f48612219aab19bf6f8c77043e27

[23:32:21]
# Verdict: **PASS**

This covers candidate `e97e65b8b`, tree `ed26add66`, against the binding scope, the trusted verifier and the hosted checks. I found no material blockers. I reviewed the supplied material only and ran nothing.

**Basis**
- The verifier status is `pass`. Its head, base, `reviewed_tree` and `tree` all equal the candidate. It ran as attempt 1 on one run, with every job listed.
- Every hosted check passed. The skipped jobs are the publish, release and Pages jobs, which don't apply to a PR.
- The tree is identical to the one SAR2 passed. The hosted `github-provider` run reproduced the wheel digest and passed 66 tests.
- Live and fixture readbacks agree on issue IDs, field IDs, option IDs and staged writes. The Status, Cost and Actual transitions match the code's skip and stage logic.
- Nothing reaches live governed writes. `perform_managed` returns `unsupported` citing #1176. `qualify_ordered` and `observe_ordered` return `None`. `dispatch_ordered` raises `Unavailable`. Unbound factories raise `host-unbound`.

| Story | Verdict | Basis |
|---|---|---|
| H1 | PASS | One create only. The marker is read back by actor and ID. PR rows are excluded. Denied maps to unsupported and throttled to pending with a delay. |
| H2 | PASS | Each edge is claimed once and read back. A competing parent gives `conflict`. Cross-repo and malformed input are refused. |
| H3 | PASS | Writes are staged and checked for latest version and manual edits before each one. A lost reply reconciles by readback. The README states the missing atomic CAS. |
| H3b | PASS | Four-place half-even Actual, complete-only Cost, staged coverage and `Unknown` for unavailable are tested and live-proven. |
| H4 | PASS | Distinct reasons and field-specific mismatches are tested. Discovery and pinning belong to the coordinator, as the README says. |
| H5 | PASS | Read-only. It reports `manual` and never applied. The live 403 gave `manual`. |
| H6 | PASS | The draft marker binds attempt, role, incarnation and operation. `recover` and `_pull` require exactly one PR with matching head repo, head and base. |
| H7 | PASS | App, workflow digest, job log, run attempt and merge parents all bind to the tree. Pending is non-terminal. Neutral, cancelled, skipped and `action_required` get no credit. |
| H8 | PASS | Push, refresh, readiness and retarget refusals are tested. `recover` is read-only. |
| H9 | PASS | It checks the default target, two ordered parents, tree and tip drift. Prior-receipt binding handles the empty post-merge run PR list. A conflicting association is rejected. |
| H10 | PASS | `recover` derives absence from a refs readback and the closed-not-merged PR state. Foreign, merged and still-present cases hold. |
| H11 | PASS | The wheel is rebuilt reproducibly and the hosted run matches it. Core alone, selective enablement and doctor are covered. The `expected_version` matrix is tested and the 0.1.0 receipt digest is unchanged. |

**Non-blocking notes** (record at closure, no action required)
- `Evidence._observe` doesn't catch `AttributeError`, for example a non-string workflow `content`. It still gives no credit, but the failure is a raw exception instead of `rejected`.
- `protected` on the fixture is a trusted input, because H5 can only report `manual`.
- The issue inventory is a single page capped at 99 rows. Beyond that it returns `uncertain`, which is fail-closed.
- The edge claim key omits `present`. Reusing one ActionKey for add and then remove fails safe to `pending`.
- `verify_receipt` now defaults to 0.2.0, so a 0.1.0 consumer must pass `expected_version="0.1.0"`. The README documents this and it fails closed.
- The shown `installed-2.json` carries no wheel digest. The wheel binding rests on the README and the hosted digest match.

**Overall: PASS.** This is a private release only. Production activation stays deferred to #1176.

Cached input 21307 new input 61107 output 10121
