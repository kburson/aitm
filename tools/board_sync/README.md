# Blocked-By sync

The `planning` branch owns dependency declarations in story frontmatter. GitHub issue state supplies close and reopen status. The sync walks paths of open issues and removes a declared blocker when another open blocker already depends on it. Closed issues and stories marked Done in planning have an empty result. Record lifecycle changes through the AITM procedure so planning and the board status stay aligned. Closing or reopening an issue changes its eligibility as a blocker for other stories.

Each run reconciles all planning stories so a later event can also repair a partial write or cover an event superseded in the Actions queue. One generated file, `.aitm/board/blocked-by.json`, carries the projected IDs in planning. The workflow retries a failed apply once with fresh inputs. It mirrors the projected IDs to the GitHub issue field that the board displays. The generated commit uses GitHub's expected-head check and preserves the declarative story records. An empty projection deletes that issue's field value.

The workflow on `trunk` handles GitHub issue closes and reopens. To relay pushes to the default-branch workflow, replace the commit placeholder in the landed `planning-relay.yml` template with the full reviewed `trunk` commit SHA that contains the relay adapter. Publish the rendered template as `.github/workflows/blocked-by-relay.yml` on `planning`. Writes made by the workflow's repository token do not trigger the push relay. For dependency edits, publish the owning change to `planning` through the normal AITM procedure. Editing a native GitHub dependency link by itself does not update the planning declaration.

Run **Sync Blocked-By** manually from `trunk` for a read-only check. Select **apply** to publish, including after an interrupted reconciliation. Workflows that close issues through their built-in token should also dispatch `aitm-planning-dependencies-changed` if they do not publish a planning checkpoint, since GitHub does not emit a new Actions run for those issue edits.

## Local relationship sync

Use the local sync through a Git checkout with Python, Git and an authenticated GitHub CLI. An agent can invoke the same commands. The local sync has three scopes:

| Command | Relationships checked for changes |
| --- | --- |
| `python3 -m tools.board_sync.local_sync single 61` | Incoming and outgoing relationships involving issue #61 |
| `python3 -m tools.board_sync.local_sync open` | Dependencies declared by open issues |
| `python3 -m tools.board_sync.local_sync closed` | Dependencies declared by closed issues |

An AITM dependency edit uses `python3 -m tools.board_sync.local_sync add 61 58` or `python3 -m tools.board_sync.local_sync remove 61 58`. The second ID is the blocker. The command updates GitHub Relationships and the planning declarations, then refreshes derived Blocked-By values. Run all three sync scopes with `--check` before the subcommand to preview changes. The first sync seeds the baseline when the declared relationships agree on both sides.

Use `make backlog` for a live blocker read. It imports GitHub UI changes through the open scope before returning the projection. `make dashboard` runs the same open sync before it reads planning. A scoped import can refresh downstream board values affected by that change. Closed stories retain relationship records and display a blank Blocked-By value. Historical dashboard builds can still read a pinned commit directly.

The baseline tracks the last matched dependency declarations and is published on the planning branch. Future runs compare both sources with that baseline, update only differences, and reject cycles before publishing. If a write leaves one surface ahead, rerunning sync reconciles it. The existing GitHub workflow also refreshes the projection on issue closes and reopens. The local path runs when invoked, with Git and GitHub as its services.

Run in this repository with the defaults. For another GitHub backlog, pass `--repository OWNER/REPO`, `--remote REMOTE` pointing to its planning Git remote, `--planning-branch BRANCH`, and `--field-id NODE_ID` before the subcommand. The GitHub issue field must be the one displayed by that project's board.

## Dedicated GraphQL qualification

Story [#676](https://github.com/kburson/aitm/issues/676) requires separate
approval before using live fixtures. The command is separate from the normal
Blocked-By workflow. Board CI exercises it against fake HTTP responses and
does not supply its dedicated credential.

Prepare the manifest using the exact observed values of preexisting resources.
The fixture repository must be private and disposable and contain exactly three
issues, all open. The target already has one baseline blocker and an existing text
issue field with a nonempty value. The distinct probe blocker starts unlinked.
The target issue, both blockers, and the text field must belong to the
approved fixture scope. The branch must be a nondefault fixture branch with
the exact approved head and an existing UTF-8 file at
`.aitm-qualification/graphql-probe.txt`. Keep the fixture free of other users,
automation, and workflows that react to its branch or issue changes.

The manifest is JSON with these exact keys:

| Key | Approved value |
| --- | --- |
| `schema` | `aitm.graphql-qualification/v1` |
| `exclusive_fixture` | `true`, attesting owner-controlled exclusive use for this run |
| `accept_branch_history` | `true`, approving the two retained probe and restore commits |
| `repository`, `repository_id` | Exact `OWNER/REPO` and GraphQL repository node ID |
| `target`, `baseline_blocker`, `probe_blocker` | Distinct objects with integer `number` and GraphQL node `id` |
| `field_id`, `field_before` | Existing text field node ID and its exact initial value |
| `branch`, `expected_head`, `file_before` | Full fixture branch ref, exact approved 40-character head, and exact prior UTF-8 text of the fixed probe file |

Obtain the approval SHA-256 from the owner independently of the manifest.
Use the separately supplied scoped token through
`AITM_GRAPHQL_QUALIFICATION_TOKEN` and pass the absolute path of the installed
`gh` binary selected for the qualification. The token must authorize exactly
the fixture operations, including issue and relationship writes, the existing
issue field, and the isolated branch commit. Default execution is read-only.

```sh
python3 -m tools.board_sync.qualify_graphql \
  --gh /absolute/path/to/gh --approval-sha256 "$approved_digest" \
  < "$approved_manifest"
```

After preflight and separate live write approval, add `--apply`. The apply
path rechecks the manifest and observations, confirms a nested relationship
cursor, verifies each mutation with an independent read, and requires typed
refusal of a stale branch head. It never creates issues, pull requests,
branches, or fields.

Cleanup restores the original field and relationship, and adds a compensating
commit that restores the original file bytes. The file content returns to
baseline while the branch retains both commits. Field and relationship
readback checks do not provide compare-and-swap, so exclusive fixture custody
is required. A contradictory observation or unknown changed branch head stops
writes. Keep the failure output for fixture-owner inspection and do not rerun
apply against an unconfirmed fixture. A later run needs a newly approved head.
Record the runtime, selected `gh` version, host, approval digest and observed
write/readback and cleanup outcome with the live evidence.
