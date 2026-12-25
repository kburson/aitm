# AITM product architecture requirements

Owner direction recorded 25 December 2026 under [product #1](../story.md). Use these requirements when designing, planning, implementing and reviewing AITM. They supersede conflicting assumptions in earlier proposals and pilot procedures. They describe intended product behavior. They grant no permission to run a deployment or change a user's resources.

## What ships

AITM is an open-source, freely distributable toolkit for agentic software delivery. Users can install it in a repository or on their machine. No AITM-hosted service or vendor account is required. A user can run an individual tool, compose a pipeline, or configure a complete delivery workflow. Local Git use does not require a hosted provider.

**Ship useful tools with no customer configuration.** A clean installation includes a foundation of reusable guards and actions and a configurable state machine. It contains no credentials, preselected accounts, repository paths, owners, URLs, repository IDs, project IDs, field IDs or special cases for the maintainers' infrastructure. Examples and test fixtures cannot become active defaults. An unconfigured installation makes no repository or board changes.

## What the user supplies

The user selects repository paths and remotes, planning and code branches, the backlog provider, the target project and field mappings where applicable. Keep project choices separate across repositories, including when they share one machine installation.

The user supplies credentials through their own local or runtime credential mechanism. Keep secrets out of the distribution, committed project configuration, logs and review evidence. Support a user-selected primary account and a separately configured secondary bot account for GitHub. Select the intended account for each operation. If a required identity is missing, stop without silently substituting another account. Carry this model into future GitLab support through its adapter.

The configured destination and the selected account's permissions both constrain each hosted operation. A credential may reach more than one project. Check the actual destination against the user's configuration before writing. Respect provider permissions, configured workflow rules and explicit operational approvals. Never grant or deny access because a repository happens to be AITM's own, or because its name matches a pilot pattern.

## How workflows are built

| Source | What the user can compose |
| --- | --- |
| Built in | The standard guards and actions supplied with AITM |
| Third party | Installable guards and actions that implement the AITM SDK |
| Local | Scripts defined by the user in their repository or local environment |

Use consistent input, output, result and error-reporting contracts across all three sources. A guard evaluates a condition and explains its decision. An action performs a defined operation and reports its result. Keep decisions separate from writes. Users configure states, transitions, guards, actions, enforcement and parameters. Changing the workflow sequence should normally require configuration alone. Keep provider-specific behavior in adapters. Preserve operation identity and reconcile uncertain effects before retrying.

## Checks for designers and reviewers

- Can an unrelated team install the same build, select its own repositories, accounts and project, and use it without editing product code?
- With no configuration, a wrong destination or a missing required account, does the tool avoid writes? Can the configured, permitted operation actually succeed?
- Can a user combine a built-in guard, a third-party SDK action and a local script without modifying the engine?
- Can AITM use its own toolkit through exactly the same configuration and provider interfaces as another team? Keep pilot restrictions in isolated fixtures. A successful fixture alone cannot establish real delivery.

Apply the relevant checks to the work in scope. These requirements do not add a new backlog dependency, mandate implementing every extension now, or replace exact design, plan and PR reviews. Record a conflict explicitly before proposing an exception.

See [workflow composition](2026-12-25-composable-sdlc.md), [SDK work](../../../012/1238/story.md) and [installed extension integration](../../../014/1438/story.md).
