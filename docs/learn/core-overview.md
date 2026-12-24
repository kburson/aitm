# AITM Core

AITM Core is the local-first workflow engine for managing stories, plans, reviews, and delivery evidence in Git. The Core wheel provides the `aitm` command and the `aitm_core` Python package.

## Which path am I using?

Start with the [local story walkthrough](core-cli-walk.md) to deliver a story in Git. Core shares types across commands. Loading a managed type does not authorize a hosted operation.

| Task | Entry point and prerequisites | What the result tells you |
| --- | --- | --- |
| Deliver a local story | With a local installation, `aitm graduate` selects `LocalBacklog` in `cli/stories.py`. Promotion uses the story state machine through `cli/lifecycle.py`. | Delivery and signoff record local evidence without a GitHub Project write. Child plan pickup qualifies a child for work. |
| Recover an attempt | Identify the failed step first. `bind` uses `recovery_binding` and `recovery_proof`, `reopen` uses `recovery`, and signoff uses `recovery_terminal`. Graduation also imports `providers/projection_recovery.py`. | Check the affected binding, evidence, terminal checkpoint or projection. An ordinary walk can load these helpers without exercising the failure branch. |
| Check a selected story | `aitm local inspect`, `local check` and `local verify` use a profile through `cli/local_checks.py`. The [installed reader](private-build.md) can read GitHub. | Inspect compares inputs, check runs a selected check, and verify assesses retained evidence. A passing assessment alone cannot close a story. |
| Diagnose GitHub access | For `aitm github doctor`, check activation, committed policy and [provider installation](../../packages/aitm-github/README.md). Missing commands, unavailable policy and a disabled extension are distinct from a running doctor reporting an unbound host. | Doctor reads `host.current()` and prints “governed writes disabled (#1176)”. It does not test a write. `Backlog.project_latest` separately requires a matching issuer and a projector. |
| Manage a pull request | `aitm managed` routes through `cli/managed_lifecycle.py`. Draft pickup observes a GitHub draft. Without a verified session the registered GitHub runtime factory returns `None`. | The public provider returns unsupported for `perform_managed` and `publish`. A trusted coordinator can supply a separate session scoped to the installation and policy. |
| Reconcile hosted closure | For [housekeeping](housekeeping.md), `adoption.Terminal` checks active scope, operation and operator authority. Its pilot guard rejects `kburson/aitm`, [Project 24](project24.md) and non-isolated targets. | An observation grants no send permission. A separately authorized isolated pilot must pass the checks again at send time. This does not authorize PR changes. |
| Interpret offline qualification | [Assessment #1437](https://github.com/kburson/aitm/blob/686f6d1d9d5efab2809eae4e933c24c9efe35a44/.aitm/stories/014/1437/plan/results.md) exercised installed commands with synthetic services. | Child delivery and parent signoff passed in that fixture. Cold preparation under the original denial policy and live adoption remain unverified by that run. |

Usage collects session data. Viewer reads planning records. The `legacy-sdlc` inventories document the previous workflow.

## Try the CLI

Use Python 3.13 or newer, Git, and [uv](https://docs.astral.sh/uv/). Download the exact wheel and release manifest from a qualified [AITM Core release](https://github.com/kburson/aitm/releases). Confirm the wheel SHA-256 against the manifest before installation.

```sh
uv venv --python 3.13
uv pip install ./aitm_core-0.1.0-py3-none-any.whl
. .venv/bin/activate
aitm --help
aitm init --help
```

To prepare an unpublished candidate, follow the [release workflow guide](https://github.com/kburson/aitm/blob/trunk/docs/release/core-m1.md). For the commands and input files to set up a repository and deliver a story, see the [local Core walkthrough](https://github.com/kburson/aitm/blob/trunk/docs/learn/core-cli-walk.md).

## Runtime components

The Core CLI uses Typer for command parsing. Pydantic validates typed records, `rfc8785` produces canonical JSON, and `ruamel.yaml` reads and writes YAML. `packaging` handles Python package identities and versions. Git stores versioned workflow and planning records. The build uses the pinned uv backend and exports the consumer qualification recipe from the workspace lock.
