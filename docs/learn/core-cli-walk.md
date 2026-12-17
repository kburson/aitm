# Walk through an ordinary local AITM story

Use this walk in a local Git repository with an existing `trunk` commit. It starts from a draft and ends with an authored Delivered sign-off. The [installed qualification](../../packages/aitm-core/tests/integration/test_core_walk.py) exercises the default local, parkingless and Housekeeping profiles.

## Activate the committed workflow

Set `workflow` and `review_policy` to the input paths outside the worktree. The default local profile keeps Ready for Plan and uses a direct Develop → Review edge with both configured candidate guards. The fixture policy requires an independent Design XPR and Plan SAR. The Git repository and planning store both stay local.

```sh
aitm --json init --local --default-branch trunk --planning-branch planning \
  --review-policy "$review_policy" --workflow "$workflow"
```

The first run prepares the configuration and reports publication pending. Commit the exact files it lists, including `.aitm.toml`, `aitm-workflow.toml` and the Git ignore update when present. Rerun the same command. The activated local installation reports `completed` and `not-applicable`.

Before accepting Design or Plan, edit these entries in the existing `.aitm.toml` tables and keep the other generated settings. The qualification permits the initial environment preparation and runs the managed check with the prepared environment.

```toml
[enforcement]
mode = "enforce"

[test]
command = "uv run python checker.py"
inputs = []
assurance = "captured-export"
prepare_network = "allow"
```

```sh
git add .aitm.toml
git commit -m "Select the local enforcement and verification policy"
git_dir=$(git rev-parse --path-format=absolute --git-common-dir)
installation="$git_dir/aitm/installation.json"
anchor="$git_dir/aitm/store-anchor.json"
```

## Graduate and describe the story

Set `draft_body` and `scope_file` to the two authored input files. Take `draft_id` from the draft result's entity identity and `story` from the number issued by graduate. Keep those returned values for the following commands.

```sh
aitm --json idea add 'Verify the local workflow' --anchor "$anchor" --installation "$installation"
aitm --json draft new 'Verify the local workflow' --body-file "$draft_body" \
  --anchor "$anchor" --installation "$installation"
aitm --json graduate --draft "$draft_id" --kind story --target refs/heads/trunk
aitm --json describe "$story" --title 'Verify the local workflow' --as maintainer \
  --want 'ordinary local delivery' --so-that 'the result is reproducible' \
  --scope-file "$scope_file" --anchor "$anchor" --installation "$installation"
aitm --json bind "$story" --session "$author" --path "$design" --path "$plan"
```

Use the numbered story returned by graduation and the actual story paths for `design` and `plan`. Retain the binding identity, generation and session from the binding result. Use those exact coordinates while authoring.

```sh
aitm --json promote "$story" --target design --binding "$binding" --generation "$generation" --session "$author"
aitm --json sync "$story" --path "$design" --binding "$binding" --generation "$generation" --session "$author"
aitm --json review open --story "$story" --doc "$design" --level xpr \
  --anchor "$anchor" --installation "$installation"
```

Write the design before sync. Its frontmatter includes `schema: aitm.doc/v1`, `story` with the issued number, `role: design`, and `title`. Use the policy-approved independent reviewer and retain the portable review originals, patch replay and identity mapping. Set `design_raw_base` to the exact raw input digest and `design_review` to the review ID returned by `review open`. If the policy requires multiple review levels, retain each qualifying review.

```sh
aitm --json review import "$design_bundle" --story "$story" --doc "$design" \
  --binding "$binding" --generation "$generation" --session "$author" \
  --identity-map "$identities" --expected-base "$design_raw_base" --record "$design_review"
aitm --json design accept --story "$story" --doc "$design" --review "$design_review" \
  --identity-map "$identities" --binding "$binding" --generation "$generation" --session "$author"
aitm --json promote "$story" --target refine --binding "$binding" --generation "$generation" --session "$author"
aitm --json estimate --story "$story" --phase refine --hours 1 --basis clock \
  --size S --priority P1 --source review --rationale 'Bounded local proof' \
  --binding "$binding" --generation "$generation" --session "$author"
aitm --json promote "$story" --target ready-for-plan --binding "$binding" --generation "$generation" --session "$author"
aitm --json promote "$story" --target plan --binding "$binding" --generation "$generation" --session "$author"
```

For Plan, set the document's role to `plan` and add the frontmatter field `source` with value `source:<baseline-commit>:<baseline-tree>`. Use the same raw-input digest and review ID conventions as for Design.

```sh
aitm --json sync "$story" --path "$plan" --binding "$binding" \
  --generation "$generation" --session "$author"
aitm --json review open --story "$story" --doc "$plan" --level sar \
  --anchor "$anchor" --installation "$installation"
aitm --json review import "$plan_bundle" --story "$story" --doc "$plan" \
  --binding "$binding" --generation "$generation" --session "$author" \
  --identity-map "$identities" --expected-base "$plan_raw_base" --record "$plan_review"
aitm --json plan accept --story "$story" --doc "$plan" --review "$plan_review" \
  --identity-map "$identities" --binding "$binding" --generation "$generation" --session "$author"
aitm --json estimate --story "$story" --phase plan --hours 1 --basis clock \
  --size S --priority P1 --source review --rationale 'Bounded local proof' \
  --binding "$binding" --generation "$generation" --session "$author"
```

For the parkingless profile, promote directly from Refine to Plan. Confirm that the same Plan admission guard applies.

## Pick up the accepted Plan

Set `base` and `base_tree` to the exact accepted Plan baseline. Choose a new attempt ID and a literal work ref under `refs/heads/`. Use the exact author session namespace and provider from the fixture policy. Convert the planning lease to implementation authority and record its binding identity and generation as `implementation_binding` and `implementation_generation`.

```sh
aitm --json bind "$story" --implementation --recover "$binding" --generation "$generation" \
  --attempt "$attempt" --branch "$work_ref" --branch-mode create \
  --commit "$base" --tree "$base_tree" --session "$author" \
  --session-namespace "$namespace" --session-provider "$provider" \
  --path "$design" --path "$plan"
aitm --json jit --story "$story" --attempt "$attempt" --attempt-generation "$implementation_generation" \
  --baseline "$base" --coverage "$plan" --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
aitm --json explain "$story" --anchor "$anchor" --installation "$installation"
aitm --json promote "$story" --target dev --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
```

Explain reports the passing Plan, exact local binding and configured preparation guards. It leaves the planning revision unchanged. Promote enters Develop and records one holder-linked attempt and one active clock. Its local result is `completed` with publication `not-applicable`.

## Verify and review the tagged work

Commit the story's change on the work branch with a subject that includes the story ID. This fixture commits a dependency-free project, its lock file, and the checker selected by the committed test command.

```sh
git switch "${work_ref#refs/heads/}"
git add checker.py pyproject.toml uv.lock
git commit -m "[#$story] Add the local verification checker"
candidate=$(git rev-parse HEAD)
candidate_tree=$(git rev-parse HEAD^{tree})

aitm --json test prepare "$story" --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
aitm --json test "$story" --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
```

The test command selects its command and containment from committed policy. Read the emitted receipt and retained logs to verify the passing result for this exact commit and tree. The managed receipt binds that result to the story and holder.

Collect a passing portable source-review record and its original reviewer response from a distinct attributable participant. The qualification fixture explicitly enables declared-manual evidence. The record binds the story, attempt, implementation generation, anchored repository, literal target, accepted base, work commit and tree, and managed capture manifest. The identity map binds participant sessions to canonical identities and provider families. Set `source_review_record` to the record file and `source_review_id` to its `record_id`.

```sh
aitm --json review pass --story "$story" --evidence "$source_review_record" \
  --identity-map "$identities" --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
aitm --json explain "$story" --anchor "$anchor" --installation "$installation"
aitm --json promote "$story" --target review --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
aitm --json evidence reconcile "$story" --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
```

An early verdict can be retained before it can activate. After the configured Review transition, reconcile the eligible verdict and confirm the Review activation before delivery. Explain reads the pinned transition, current proof and eligible command without changing the story. A missing or stale managed receipt yields a held guard with its reason. The nominal profiles leave these directive placements empty. An unavailable configured directive is reported by name at the held boundary.

## Observe a separate integration and sign Done

From another worktree on the literal reviewed target, a separate Git identity performs the integration. This example uses a merge commit. Its first parent is the accepted target tip and its second parent is the exact reviewed work commit.

```sh
git worktree add "$integration_worktree" trunk
git -C "$integration_worktree" -c user.name="$integrator_name" \
  -c user.email="$integrator_email" merge --no-ff \
  -m "Integrate reviewed story #$story" "$candidate"

aitm --json deliver --story "$story" --review "$source_review_id" \
  --merge-base "$base" --method merge --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
```

The author invokes `deliver` to record verified observation of that Git result. The receipt identifies the reviewed source, literal target, method and resulting commit. The Housekeeping profile calls this phase Record delivered work. Enter it after verified delivery is present.

```sh
aitm --json promote "$story" --target record-delivery --binding "$implementation_binding" \
  --generation "$implementation_generation" --session "$author"
```

The default and parkingless profiles close directly from Review. Write the retrospective under the story's retro directory. Describe the outcome, the verified integration and what a future maintainer needs to know. Invoke the author’s sign-off from the implementation worktree.

```sh
aitm --json signoff --story "$story" --retro "$retro" --confidence 4 \
  --binding "$implementation_binding" --generation "$implementation_generation" \
  --session "$author"
aitm --json show "$story" --anchor "$anchor" --installation "$installation"
```

Confirm Done with a delivered disposition and the signed retrospective. Local authority reports publication `not-applicable`. Run the identical sign-off in a new CLI process to read the original operation ID. The story journal and Git refs stay at the same committed result.

The separate shared-planning qualification exercises the default publication attempt without an explicit push flag. A write accepted by shared Git can report `completed/pending` if its acknowledgement is lost. Use a fresh `show --refresh` against the anchored installation to verify that the local and shared commits match and the original transition is retained.

See [Housekeeping checks](housekeeping.md) for fresh defaults, custom adoption and manual reconciliation.
