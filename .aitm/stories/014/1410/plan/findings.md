# #1410 · Can one reusable bot supply independent review?

2026-12-22 UTC · [Issue](https://github.com/kburson/aitm/issues/1410) · [Offline experiments and results](controls.md) · [Installed baseline](../../1404/plan/findings.md) · [Prior merge evidence](../../1405/plan/findings.md)

**Supported as a candidate for a review trial. Refuted for unrestricted shared credentials. Inconclusive for safe autonomous landing.** No new GitHub App is required to try a machine user. Keep #1401 paused for owner consideration. No account, credentials, hosted fixture, permission changes or product changes were made. Research administration only.

## What is true on this repository

At trunk ef367568f32a01fd5f0e5350e7ecea676a80d65a the authenticated principal had admin access to this public personal repository and was the only direct collaborator observed. Recheck with the repository permissions and collaborators APIs. The effective trunk rules and active ruleset 26821811 showed a required PR, strict checks, zero approvals, no required reviewers, no code owner requirement, no stale review dismissal, no last push approval and an empty bypass list. No CODEOWNERS file was tracked. A PR could meet these review settings without any bot decision.

Actions defaults to read and cannot approve PRs here. The one required check is Integration cap and #1045 coverage floor from GitHub Actions ID 15368. It succeeded on PR #1409 head 9d0356bf4. The same name appeared as skipped on the landed commit. These are different events and revisions. [Workflow condition](https://github.com/kburson/aitm/blob/ef367568f32a01fd5f0e5350e7ecea676a80d65a/.github/workflows/coverage-pages.yml#L219-L231). The PR reviews API returned an empty list despite the [independent delivery evidence](../../1400/retro/close.md). Check actual review records and trusted successful runs for the exact candidate. A check label or external review receipt alone cannot prove both.

## Minimum separation

| Role | Authority and custody | Revocation |
|---|---|---|
| Implementer | A trusted publisher may attribute approved topic branch operations to the user. The worker receives a patch workspace, no owner session, raw keys, shared credential helpers, privileged workflow changes or policy writes. | Stop the worker and invalidate its operation grants. |
| Reviewer | Bind a distinct agent session before reading requests. An orchestrator is eligible only if it did no implementation and cannot adopt the writer session. A separate trusted service keeps the machine credential and submits only the independently decided review for the authorized repository and PR. Never run candidate code beside credentials. | Cancel the grant, invalidate previous decisions, revoke the credential or remove bot access. |
| CI | Use GitHub-hosted Actions in an isolated job. Independently verify repository, approved workflow revision, source, base, tested tree, attempt and outcome. Deny secrets and writes to candidate jobs. | Cancel and invalidate superseded runs and changed policies. |
| Landing | Keep disabled. A trusted actor would need exclusive enforcement over target writes and current approval, CI and stop state. A raw owner shell invalidates that assumption. | Stop before effect must prevent it. Reconcile any uncertain result independently before another attempt. |

GitHub permits [one additional free automation account](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) created by a human. A [personal repository collaborator](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys#machine-users) receives write access. Reusing one account concentrates risk across repositories. [Fine-grained token limitations](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) include repository collaborators. Do not assume a review-only token exists. Keep the bot out of the implementation environment and [repository workflow secrets](https://docs.github.com/en/actions/reference/security/secure-use). GitHub manages the [built-in Actions identity](https://docs.github.com/en/actions/concepts/security/github_token).

A candidate native guard is a sole bot catch-all [CODEOWNER](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) plus required owner review, stale dismissal and last-push review. Test uncovered paths, policy edits, dismissal, other reviewers and bypasses first. [Rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) alone do not attest the reviewing agent. Verify the designated numeric account ID, PR, effective [review state and commit](https://docs.github.com/en/rest/pulls/reviews), independent agent decision and current base. A rejection remains binding until a fresh authorized decision.

## Evidence and limits

- The decision table ran 31 cases across 125 assignments of five labels to three agent roles. 250 permitted and 3,625 denied as specified. No live provider calls. Role assignments and evidence were inputs. This demonstrates provider neutrality of the proposed policy only.
- Shared access exposed all five synthetic capabilities, including overwriting rejection. A restricted macOS process blocked all five including a child read. A separate process-channel simulation denied 18 writer attempts including role impersonation, recorded both reviewer outcomes in separate trials and retained rejection. These are synthetic controls, with no actual GitHub account switching, keychain isolation, IPC hardening or full agent containment proof.
- GraphQL introspection again showed expected head on MergePullRequestInput, no expected base, null trunk queue, and before/after OIDs without PR binding on RefUpdate. The cached decision became unsafe under six changes. Equal heads persisted in five. Ambiguous replies remained held over two modeled restarts without resend. A prior independent check does not guarantee the same facts at the instant of mutation.
- Replayed the #1404 installed broker cases. All six refused with zero dispatches. No working trusted authorization service was observed. An installed build cannot yet turn the proposed architecture into a qualified operation.
- Downstream check outside the checkout with an empty home, cleared environment and no gh on PATH. Installed offline from cached dependencies and Core 0.1.0 wheel f60a177c36c1adfdcae9340fc1037cd99b11467b694dbf37b0ff1616f5b208da. Confirmed GitHub extension absent and CLI help successful. Added GitHub 0.2.0 wheel 4a185bd6331647121c89bb37a28e9f0e088ed4e4d1661efe0c1bde927ac7551a from 5a2b0f789 with no provider source changes to trunk. Imports, help and dependency checks passed. This proves startup only. Before release repeat on clean machines, run a local story round trip, verify optional GitHub reads with user authorization and no custom App, and refuse unqualified writes without requiring a bot to use Core.

## Recommendation for owner consideration

First prove a single non-merge review using an isolated publisher and independently controlled bot channel on a disposable private repository with equivalent enforceable rules. Confirm available private repository protections before provisioning. Use two PRs with identical source objects. Require exactly one authorized review, rejection honored, and no unauthorized review after substitutions, role escalation, expiry, withdrawal or restart. Include account revocation, policy edits and cleanup with owner deletion and independent absence checks. No trial authorization is implied. If isolation cannot be established, retain the current refusal. Even a successful review trial leaves #1176 qualification, atomic landing, #1402 and the production decision open.

## Agent Cost

Two-hour research ceiling. Partial Actual coverage from the Refine event to the research checkpoint only. Engaged time, idle and billing unknown. No PR or implementation.

| Activity | Cached input | New input | Output | Billed USD |
|---|---:|---:|---:|---:|
| Codex research | Unknown | Unknown | Unknown | Unknown |

Observed window 2026-12-22T18:27:37Z through 2026-12-22T18:30:57Z.
