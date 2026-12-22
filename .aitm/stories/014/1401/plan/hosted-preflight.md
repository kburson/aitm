# #1401 · Hosted feasibility preflight · 2026-12-22 UTC

Refinement only. [Research](../../1405/plan/findings.md) and [replan](../../../000/1/plan/2026-12-22-self-adoption-replan.md). No grant or live test. Confirm an existing approved environment before considering provisioning. Use this decision before estimating any new harness work.

## Required observations before a trial

- Record the approved private disposable repository and immutable numeric identity, temporary namespace, named owner, cleanup deadline and recovery contact. No production refs, data or inherited pilot permissions. Require a default branch with the relevant rules, a separate target for the controlled trial, two source branches pointing at the same objects and two simultaneously open PRs. If isolation or representative policy cannot be established, stop.
- A trusted authorization service must verify installed revision, workflow, operation, issue, role, attempt, current epoch, CI issuer, tested candidate, designated PR, base, head, review and stop state. It must serialize grant changes and dispatch or supply an equivalent atomic fence. Its durable claim store survives process loss. The requesting worker cannot read writer credentials, impersonate a proof issuer, directly issue writes or alter the service policy. Demonstrate that with independent readback of the host configuration and denial probes on approved test resources.
- A repository-scoped writer requires repository contents and PR mutation capability only within the isolated grant. No rules administration, proof issuance, deployment, secrets or workflow editing. Establish who else can update the target. Require enforceable single-writer control even across user, automation, bypass and retry routes. If PR write also confers a review capability, independently restrict accepted reviews to the named, different reviewer identity. Refuse self-issued evidence.
- A separate CI issuer may publish only its own trusted test results. A separate reviewer may attest to the exact candidate. Neither may update the target. A separate observer needs read access to repository, PR, checks, reviews, relevant policy and audit evidence. An administrator outside the test controls temporary policy and teardown. No admin token or raw credential enters a probe or receipt. Validate these effective capabilities on the designated resources before any effect.
- For #1400 separately identify a disposable project, dedicated items, allowed fields and actors, operation receipt store and read-only observer. Use the supported Project 24 subset and a copy of the binding contract. No changes to real board schema or existing pilot claims.

## Falsification and recovery

Record exact initial refs, rules, actors, PR IDs, test tree, authorization generation and expected operation outcomes. With a stable positive control permit one authorized effect. Repeat with identical Git objects and another PR, changed base or head, revoked review, replaced CI, expired authority and stop-before-write. Require zero unauthorized updates. For write-before-stop require one attributable effect and a later stop. Lose the response before and after effect, restart twice, compare authoritative observations, and prove no duplicate. Ambiguous outcomes remain held until independent observation. Any missing evidence fails the trial. Retain sanitized immutable receipts and verify teardown of only the approved disposable resources.

## Current evidence

At trunk 5a2b0f789 the effective rules included PR and strict status checks, no merge queue, zero approving reviews required. The inspected active ruleset returned an empty bypass list. The current session could not list app installations (HTTP 403, GitHub App token required). This provides no evidence about the existence of a qualified broker or available test actors. Existing injected controls establish refusal only. Until approved resources and effective identity separation are demonstrated, leave governed dispatch unavailable. #1176 retains full hosted qualification and separately approved activation.

## Owner resource decision · 2026-12-22

This supersedes the earlier restriction on creating a disposable repository. The owner authorizes new test repositories in their GitHub subscription as needed and requires deletion at the end of the trial. Do not create GitHub Apps requiring installation into GitHub. No authority to change production settings, create another project, install a new service or invite actors follows from that permission.

Before creating a private disposable repository, confirm a working deletion route, capture the operator, chosen unique name and timebox, and rule out a pre-existing repository. On creation record its immutable ID. On completion or failure recheck ID, owner and name, delete only that repository, then verify absence with the authenticated owner. Do not reuse or remove unrelated repositories. Preserve sanitized receipts outside the disposable repository.

The active CLI session advertises repository and project scopes and omits delete_repo. The owner is the only direct collaborator returned on kburson/aitm. Neither observation establishes separate trial credentials. No repository was created. Check available existing identities and a scoped cleanup route first. Evaluate the built-in Actions identity for CI observations only after verifying its permissions and trusted workflow. Never count two actions from the same unseparated identity as independent writer and reviewer proof.

The owner now requires a presented list and explicit approval before any repository deletion, including newly created fixtures. See [#1408](../../1408/plan/findings.md). A separate disposable private Project was authorized for #1400. This does not grant #1401 independent actors.

## After #1400 · 2026-12-22 UTC

At [ef367568f](https://github.com/kburson/aitm/commit/ef367568f32a01fd5f0e5350e7ecea676a80d65a), rerunning the #1404 controls against the installed packages produced zero dispatches. Well-shaped, replayed, expired-marker and wrong-actor-marker examples all matched the request shape. All four, a wrong intent and absent qualification received unqualified-broker. The synthetic host resolved no PR operation. #1400 supplies restart evidence for projection only.

Authenticated inspection found one CLI account and one direct collaborator, both kburson. Actions defaults to read and cannot approve PRs. The [delivery pilot](https://github.com/kburson/aitm/blob/ef367568f32a01fd5f0e5350e7ecea676a80d65a/.github/workflows/delivery-pilot.yml) can attest with read-only contents on this repository. It supplies neither the independent writer nor a reviewer for a disposable repository. Trunk ruleset 26821811 was active with no listed bypass actors, strict checks, zero required approvals and no queue rule. Merge and enqueue inputs expose expected head only. RefUpdate exposes before and after OIDs without a PR or review binding.

The owner can remove listed fixtures through Settings. Before provisioning, identify an approved independent writer or broker, reviewer and trusted CI issuer, then verify their actual separation and stop controls. No existing authority was demonstrated. Keep dispatch disabled and refinement open. No hosted #1401 effect attempted.
