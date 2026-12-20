# Rehearse a private AITM build on macOS

From the root of a clean, trusted local checkout at the reviewed commit, use Python 3.13 and uv with access to pinned build requirements. Keep the previous working aitm launcher in ~/.local/bin.

```sh
uv run --locked --python 3.13 python tools/qualification/self_adoption.py
```

Each run creates a private directory under `~/.local/share/aitm/project-builds/<commit>`. Record the printed path privately. A successful run leaves manifest.json with the commit and tree, wheel hashes, dependency inventory, interpreter and imports, previous launchers and Usage roots. Keep it local. The probe validates the shipped Done entry workflow and both supported registry placements and exercises CLI startup. The simulated interruption and restore touch only scratch symlinks. There is no live activation. Disregard any incomplete directory without a manifest and repeat from a clean checkout.

## Qualify the local input reader

Use this Python entry point only for an approved read of the existing project. No CLI route, lifecycle action or installation is required. The selected GitHub CLI account can have write access. The reader restricts the calls it makes. It does not grant, revoke or narrow the underlying login.

Keep an independently reviewed selection outside the checkout. Pin the manifest SHA-256, private interpreter and sibling aitm launcher digests from the private build, the reviewed GitHub CLI executable digest, its authorized login home and numeric account ID. Check the build revision and tree against the reviewed source. Do not derive expected values from the runtime being tested. Select a clean checkout with literal local trunk and planning heads matching GitHub, and a candidate based on that trunk. Keep the policy UUID, repository ID, project item ID and each issue number and database ID distinct.

Run a private harness from a neutral directory with the selected venv's absolute Python executable and isolated flags `-I -B`. The following illustrates the input from that reviewed selection. Path variables are absolute Path objects. No tokens belong in the harness.

```python
from aitm_core.local_checks.inputs import Build, Selection
from aitm_github.local_inputs import Access, Key, observe_installed

build = Build(manifest, manifest_sha256, interpreter_sha256, launcher_sha256)
selection = Selection(checkout, build, project_uuid, repository_id, trunk,
                      planning, candidate, candidate_tree)
access = Access(gh, gh_sha256, login_home, actor_id, repository_id, item_id,
                Key(1, parent_id), Key(1239, issue_id), Key(1240, dependent_id))
observation = observe_installed(selection, access)
```

Compare two independent processes with the reviewed coordinates and both directions of each relationship. Require 15 fixed GET invocations per observation. Check the account at both ends, the five Project 24 values, issue body and acceptance digests and Git heads. The 60-second single-use deadline applies only to the reader. An absent login, partial page, unavailable input or conflict stops qualification. Check missing-login behavior separately. Exercise rejected writes only against a double. Preserve private evidence, including unchanged refs and absence of new anchors. Never log raw bodies or credentials. This check alone cannot establish acceptance, delivery or readiness to close.
