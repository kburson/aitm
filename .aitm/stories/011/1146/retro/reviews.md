# Independent review and disposition

## Source review · Grok 4.7 Build Fast

Input SHA256 fcc24ee79f0ff945e2c288955d6a0d3f5cdb2ee3fd9441110760a8d4f298dc17

**PASS**

Reviewed `91782987f2a95c1be5615b7453f9c294a8a3fe85`, whose tree is `dcd74b9c511acefffe08f086451c26ff9743c60e`, against parent `ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21`.

* `ReadRepository` is one object per non-refresh `show`, `list`, and `explain`. It caches only successful full-OID tree and blob reads, positive `is_commit` and `has_regular_blob` results, and successful `check-ref-format` spellings. Misses, `None` blobs, and exceptions are not stored. Callers receive a copy of cached blobs. Ref tips, worktrees, and ancestry stay on the live `Repository` methods. `--refresh`, `search`, `discuss`, and `rebuild` still use `Repository`.
* `read_routes` only special-cases a leading `--json` and then `show`, `list`, or `explain`. Those invocations get the fixed route table and skip the managed-catalog import. Typer still parses the command. Other argv shapes keep the full route map.
* Directive models and `WORKFLOW_BUILTINS` moved with the same fields, order, and re-exports. `evaluate_registration_guard(call, installation, binding, checked)` remains a module-level seam and forwards those four arguments. `local_delivery_guard` is still called with `signing`. The evidence-reducer import runs only inside story folding.
* New tests cover reuse, failed spelling and object checks, blob misses, caller mutation, a fresh repository per read, the refresh and search bypass, and the `--json show` versus `--help` startup split. The registration seam stays patchable for the existing guard test.

CI and new installed timing are pending and are not part of this verdict.

Accepted. The reviewer found no source blocker. Timing and hosted checks remain separate gates.

## Final independent XPR · Grok 4.7 Build Fast

Input SHA256 366115c0b4af04ab08a113a91cc0a1c84f680ba4b4f156b138cbe6e901020f56

**PASS.** PR #1174 at head `91782987f2a95c1be5615b7453f9c294a8a3fe85`, tree `dcd74b9c511acefffe08f086451c26ff9743c60e`, on trunk `ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21`, meets the #1146 landing bar in the supplied evidence.

Each command’s 20 post-warmup samples meet both binding ceilings. Nearest-rank p95 is the 19th sorted value. Nothing was trimmed. Reported medians and p95 values match the raw nanosecond lists.

| Command | Median | Ceiling | p95 | Limit |
| --- | ---: | ---: | ---: | ---: |
| show | 435.399 | 453.616 | 469.042 | 534.578 |
| list | 434.627 | 459.799 | 460.924 | 692.524 |
| backlog explain | 638.662 | 739.185 | 706.585 | 821.222 |
| bound dev explain | 993.067 | 1221.167 | 1072.647 | 1372.109 |

The scorer compares a full JSON digest with installed trunk after removing `operation_id`, and it checks `local == completed`, index source, pinned tree, and explain guard counts (1 backlog, 2 development). All 80 rows are in `installed.json`. The aspirational targets are missed on all four; they are not binding. One show sample is 552.221 ms, above that command’s p95 line, and the 19th value still passes.

The diff matches the allowed implementation. Directive models and workflow slot definitions are split out of the extension and provisioning modules. Registration and delivery-guard imports in `cli/explanation.py`, and `EvidenceState` in `index/build.py`, are lazy. `ReadRepository` is one object per non-refresh show, list, and explain. It caches only successful full-object reads and successful ref spellings, copies blob maps, and leaves misses, ref tips, and other repository methods live. Refresh, search, and other actions use `Repository`. Argument parsing stays on the existing argparse and Typer path. The supplied diff shows no worker, Git parser, persistent cache, or gate change. Publish, Pages, and published-wheel jobs are skipped.

Fault parity on the wheel `c6b56e59…` matches trunk for help, invalid and missing IDs, refresh, anchor, code ref, symbolic ref, and SQLite failures. The installed-candidate run passed 4,465 tests with the expected Linux-namespace skip, including both registration-guard variants and the 57-route surface. The listed hosted test, install, qualification, and coverage jobs succeeded.

**Remaining risks**

- Refresh trusted verification before merge. `initial.json` records tree `dcd74b9…` and status pass, but `tested` is `bc49edb0…`, and `verified_at` 21:50:46Z is earlier than the git shards, installed-wheel jobs, and wheel qualification.
- The scored wheel digest is not inside the verifier record. The refresh should bind that wheel to tree `dcd74b9…`.
- `reviews.md` is cited and not included here.
- `read_routes` selects `_FIXED_ROUTES` for every show, list, and explain prefix. Help, fault parity, and the 57-route run cover that behavior; the route table itself is not in the diff.
- Paired medians are supplemental. On that host, trunk is slower than the December 14 reference medians, so clearing those older ceilings is a stricter absolute result.

### Disposition

Accepted both reviews. The source verdict above is retained separately. The verifier binds the tested synthetic merge commit to its tree. The wheel was independently rebuilt using uv build --offline --wheel --no-sources on a git archive of tree dcd74b9c511acefffe08f086451c26ff9743c60e. Byte comparison with the scored wheel passed with SHA256 c6b56e59c7a10474cb1c1b7c64245086be09db80a7c2a8847a3fc4e486708d77. The paired comparison remains supplemental. CLI surface and fallback tests passed. [Final verifier](reverified.json).
