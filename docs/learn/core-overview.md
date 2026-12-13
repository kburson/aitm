# AITM Core

AITM Core is the local-first workflow engine for managing stories, plans, reviews, and delivery evidence in Git. The Core wheel provides the `aitm` command and the `aitm_core` Python package.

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
