# Planning branch protection

AITM expects the host to block deletion and force pushes and require linear history on the planning branch. By default, missing protection keeps this setup check pending. If your host offers the rules, configure them and rerun `aitm init`.

For a private personal repository on GitHub Free, you can upgrade to GitHub Pro and stay private, or switch to public visibility if everyone may see the code, planning records and commit history. Either way, configure the branch rules afterward. AITM never buys a subscription or changes visibility. [GitHub plan availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

## Permit a local decision

To allow users to accept a verified provider limitation, add this line to the existing `[enforcement]` section in committed `aitm.user.toml`. Keep your existing mode and other settings.

```toml
planning_protection = "allow_acknowledgement"
```

Use `"required"` or omit the line to require enforcement. The policy only permits a choice. Each authorized user must accept for their own clone.

1. Run `aitm init` in an authorized provider session. Read the warning about the specific controls the host cannot supply. Writers using another client could delete the branch, overwrite history or introduce merge commits if those safeguards are absent.
2. To proceed, run `aitm init --accept-planning-risk` from a terminal. Type the displayed repository and full branch name exactly. AITM checks the target again before recording your decision. To decline, press Enter. JSON and unattended runs cannot accept.
3. Run `aitm doctor`. A warning remains visible after acceptance. Check all other pending items. An accepted risk never counts as host enforcement.
4. Run `aitm init --revoke-planning-risk` to remove the local choice, even offline.

The record lives under the Git common directory in `aitm/protection/acceptance/current.json`. Worktrees of a clone share this file. It records the actor, UTC time, store, provider, host, repository, branch, visibility, missing controls and warning version. A different actor cannot use it. A confirmed change to that scope, loss of authority, stricter policy or available protection invalidates it. An inconclusive check pauses readiness without granting permission. Normal new commits do not require fresh consent.

## Provider requirements

The launcher must bind a trusted read-only inspector. An unbound session stays pending. The GitHub adapter uses an explicitly configured `PlanningProtection` session for `origin` and `refs/heads/planning`. Supply independently checked repository and actor IDs, visibility, expected commit and the ruleset ID for an existing ruleset. For a private personal repository with no available ruleset, pass `ruleset_id=None`. The trusted exchange must report an explicit upgrade response through `ProtectionFailure` for both protection APIs. The adapter checks administrator access and repeats the observation. Missing credentials, a generic 403 or a timeout cannot authorize acceptance. No credentials are stored in the choice.

Other providers implement `inspect_protection` and supply their own guidance. They can verify private branch protection directly. Only confirmed unavailable controls are eligible for acknowledgement. All remaining controls must be verified.

For an authorized private session without a ruleset, the launcher can use the installed adapter below. Supply a read-only `get(path)` that returns the HTTP status, headers and complete decoded JSON from GitHub. It must reject redirects, incomplete responses and pagination. The adapter distinguishes a plan restriction from other errors. No ambient credentials are used.

```python
from aitm_core.cli.app import main
from aitm_github.host import configured
from aitm_github.protection import PlanningProtection, planning_reads

inspector = PlanningProtection(
    repository, repository_id, actor_id, True, expected_tip, None, planning_reads(get)
)
with configured(inspector):
    raise SystemExit(main())
```
