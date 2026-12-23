# #1402 · Configurable planning branch protection

Proposed product design for review, December 23, 2026. Examined trunk c85b47b69 and planning 4ceb13654. No policy change or acceptance for any user.

## User experience

A private repository owner can keep their current subscription and visibility after acknowledging the specific protections the host cannot provide. Describe subscription and visibility options only when the provider confirms they apply. For a personal private repository on GitHub Free, use this warning

> GitHub Free doesn’t support these protections for your private planning branch. Someone with sufficient write access could delete the branch, replace recorded history with a force push or introduce merge commits that complicate recovery. AITM’s local checks cannot stop changes made by other clients.
>
> You can upgrade to GitHub Pro to keep the repository private, or make the repository public on GitHub Free. Only choose public visibility if anyone may see the code, planning records and commit history. Either way, configure the branch rules and rerun setup.

Show the actual repository and branch. Describe only unavailable controls. Offer to stop, configure protection and recheck, or explicitly accept when policy permits. Never purchase, change visibility, grant access or adjust host settings. See [GitHub availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

## Proposed configuration and consent

Use the existing committed aitm.user.toml policy under [enforcement] with an optional planning_protection setting. The default "required" preserves every existing installation. The value "allow_acknowledgement" permits an individual choice. Explain the setting when blocked. Missing policy stays strict. Invalid values fail validation. No changes to existing example or active policies required for adoption. Committing a permission never accepts risk on behalf of another person.

For a permitted target, rerun init with an explicit accept-planning-risk option, show the warning and require interactive confirmation naming the exact target. Cancel, EOF, unattended invocation, JSON mode and generic yes never create consent. Normal setup never silently opts in. Recheck the target and capability before recording. Provide a revoke-planning-risk option to remove the local choice even offline. No secrets, prompt transcripts or raw responses.

Keep a separate versioned configuration record under the existing Git common directory at aitm/protection/acceptance/<route>.json, written atomically. Include provider and host, immutable repo ID and name, remote, ref, store UUID, visibility, verified actor ID, exact missing controls, reason, warning version, explicit accepted value and UTC time. Match all of these identity and risk fields before reuse. Share only across worktrees of that clone for that actor. Ordinary tip changes do not trigger another prompt. A different actor or clone must decide independently. Remove stale acceptance after verified protection, revocation, stricter policy or confirmed scope or risk change. Do not reuse on an inconclusive check.

## Provider and readiness behavior

Core owns the policy, acknowledgement and readiness decision. Extend the existing ProtectResult contract with optional typed capability evidence for unsupported controls, preserving old contracts. A bare unsupported, missing adapter, generic 403, rate limit, timeout, denied permission, ambiguous response, incomplete identity, wrong tip or disabled but available rule stays pending. Do not convert a manual check into an exception. Confirmed available controls must still pass. A provider that verifies all rules takes the ordinary protected path, including on a private repository. A future GitLab adapter supplies its own evidence and guidance. No GitLab implementation or plan table in Core.

GitHub adapter must support inspection without a ruleset ID when the plan prevents ruleset creation. Independently confirm authenticated admin, personal private repo identity, visibility and exact ref and tip before interpreting provider responses. Use positive upgrade-required evidence for both rulesets and classic protection, with sanitized errors. If a provider cannot establish that specific limitation, hold. Do not assume every private repo needs Pro. Verify effective rules when available, including after upgrade. Keep the existing protected path intact.

Init and doctor should distinguish verified protection, unavailable with risk accepted, and unresolved. Only the middle state with matching consent clears the protection prerequisite with a persistent warning in human and structured output. Preserve all other blockers, local-only behavior and actual host evidence. Doctor currently reads retained evidence. Require fresh provider verification to rely on an exception, with no consent writes by doctor. When offline show last-known consent separately and hold. An upgrade makes the old exception inapplicable even if rules are still missing.

## Delivery and checks

Test existing config, explicit decline, acceptance persistence and revocation, changed identity and missing rules, refused generic errors, upgrade before and after configuration, and a provider fake with private protection available. Exercise the installed CLI using fake transports and a fresh process for init and doctor. Verify no automatic PR effects, purchases, visibility changes, changes to unrelated gates or fabricated protection. Keep implementation choices such as model and option spelling, test layout and transport normalization with the builder.

This is a product feature. Existing #1402 pilot criteria and real protection stay in force unless separately amended. This document grants no pilot execution, hosted writes or migration. No change to delivery review or sibling ranks.

## Review clarifications

Proposed defaults after the independent builder check. Require the provider's verified authority for initial acceptance and every reuse. For GitHub this means the same authenticated administrator. A collaborator cannot inherit the administrator's choice. Confirmed loss of authority invalidates that choice. A timeout or generic access error is inconclusive and blocks reuse without erasing it.

Doctor may invalidate the local exception on a confirmed disqualifying change, including verified protection, by removing the record atomically. It cannot create, renew or enlarge consent. Failure to invalidate is an explicit pending error requiring local repair. Once invalidated, returning to the old conditions requires a fresh decision. This applies to changes actually observed by AITM. No polling or additional service.

Exercise the registered GitHub host path as well as the injected planning inspector. The ordinary GitHub host currently reports manual evidence. A standalone inspector test alone does not demonstrate the feature to an installed user. Test privilege loss and restoration, temporary errors, disqualifying changes seen only by doctor, and persisted revocation.
