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
