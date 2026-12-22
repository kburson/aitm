# Self-adoption and release readiness · 2026-12-22

**Hold #1260 in Planning until #1402 passes on the real repository.** The owner chose new defects and preservation of both historical closures. The prior M03 plan needs renewal before pickup.

## Why the board said Done

The [accepted contract](../../../012/1243/design/self-adoption.md) allowed seven bootstrap records to be closed manually. It still required a complete installed pilot, verified recovery and separately authorized activation. The [operator card](https://github.com/kburson/aitm/blob/9f67dbd71/.aitm/stories/012/1249/retro/operator-card.md) narrowed the experiment to a disposable host, excluded migration and explicitly withheld signoff.

On December 19 the [#1249 closeout](https://github.com/kburson/aitm/issues/1249#issuecomment-7873075735) credited a packaged CLI walk on f4c112179 and a coordinator calling Host, Backlog and Projector on a disposable repository. GitHub closed the story at 19:10:38 UTC. The [#1243 closeout](https://github.com/kburson/aitm/issues/1243#issuecomment-7873076271) relied on the child closures two seconds later. Both reserved production activation. The records establish the evidence used but do not establish authorization to waive the original acceptance criteria. They identify the account, not who operated it.

Two independent reads per issue through the rebuilt installed GitHub provider agreed across all eleven Project 24 fields. All seven Disposition choices resolved. Both were Done and Delivered, linked to #1257 with Actual, coverage and Cost blank. Both v0 headers still said Dev. The manual route permitted credit for separate component demonstrations without a receipt tying them to one real cutover. The #1356 advisory qualification did not supply it. No retroactive native completion is appropriate.

## Repair sequence

1. [#1399](https://github.com/kburson/aitm/issues/1399) covers migration. Installed preview at 19272643b inventoried 795 stories and 9,476 events. At 2b64d1895 it inventoried 799 and 9,490 after defect tracking. Both reject core.children.reconciled at #1171 line 5 and #1380 and #1381 line 6. The other 52 findings are unresolved issuance sources for #470–521. Preserve those holds until individually resolved. Neither run provided a cutover prediction.
2. [#1400](https://github.com/kburson/aitm/issues/1400) requires durable graduation recovery with authenticated projection readback. The prior direct fixture cannot prove controller restart.
3. [#1401](https://github.com/kburson/aitm/issues/1401) covers the unavailable [managed provider](https://github.com/kburson/aitm/blob/5a2b0f789/packages/aitm-github/src/aitm_github/githost.py#L116-L127). [#1176](https://github.com/kburson/aitm/issues/1176) remains open for live qualification. #158 found a moved-base failure, #159 closed Not Planned and its replacements addressed CI. No qualified atomic landing follows from them.
4. [#1402](https://github.com/kburson/aitm/issues/1402) depends on #1399, #1400 and #1176. Require fresh controlled resources, bound authority, independent review, a rehearsed recovery package, signed source and policy evidence, all 14 runtime results and real Project 24 readback. Obtain the specific live window before production effects. Prove that absence, partial state, restart and drift fail safely. Keep the old launchers available. No reuse of the earlier pilot identity, grants or receipts.

## Installed release experiment

Two separate clean clones of trunk 5a2b0f7897272eae3c89d2b16337d6c9d44b798f built offline with Python 3.13.9 using [the qualification utility](https://github.com/kburson/aitm/blob/5a2b0f789/tools/qualification/self_adoption.py). Each installation used hash-checked dependencies, passed dependency validation, verified module origins and loaded 14 configured guards in both policy profiles. The utility exercised an isolated launcher switch and restoration. This tests configuration and packaging only.

All six wheel digests matched. Disposable copies with a changed wheel, changed requirements or a changed installed module each failed before CLI execution. This does not authenticate a publisher. The two builds used the same machine, toolchain and cache. Each of 407 non-metadata payload files matched its installed bytes, with no extra non-cache files in the six package directories. All four installed CLIs passed --help from a temporary directory with isolated HOME. The following receipt contains the source tree, SHA-256 wheel digests and digest of the sorted JSON mapping of relative file names to SHA-256 values.

~~~json
{
  "files": 407,
  "payload": "eb78d1f8f53bc7a57d6fee63b42a0ef9aa22a4210bb6c0455e9e1207048900d0",
  "revision": "5a2b0f7897272eae3c89d2b16337d6c9d44b798f",
  "tree": "39f8f81cc6ffed52971ac94ffcf8d1d1cd042ebf",
  "wheels": {
    "aitm_agent_cost-0.1.0-py3-none-any.whl": "fa7a813459317f2b34733d60be353df7057b59112cdc14f0f9ba0f4ebe38a41f",
    "aitm_core-0.1.0-py3-none-any.whl": "3e4e521da0e379da810ec6ac2d309bc66d7038125423b0216b8687fe2b0565e3",
    "aitm_github-0.2.0-py3-none-any.whl": "4a185bd6331647121c89bb37a28e9f0e088ed4e4d1661efe0c1bde927ac7551a",
    "aitm_tia-0.1.0-py3-none-any.whl": "d646b2c4d6f9acc730a789d6bfd1878971e3a402bc4a37593d52876e2148cb54",
    "aitm_usage-0.1.0-py3-none-any.whl": "4232c38b78fe30ec2ea345bb7f6c7495d0349efea9e97912cb3050686d11319f",
    "aitm_viewer-0.1.0-py3-none-any.whl": "e8f60e6746157d41fbd3b11c7373de6cd9e94384d658ed37f0c7811c50a7fd6f"
  }
}
~~~

The global Core, TIA and effort links still used 0edce47af26f, 111 commits behind. Usage has an independently managed installation. Three wheels changed without a version change from that prior project build. The current six-wheel utility excludes aitm-history, which pins GitHub 0.1.0 while this build ships 0.2.0. Resolve the compatibility and supported package list before claiming a complete product release. The [Core publisher](https://github.com/kburson/aitm/blob/5a2b0f789/.github/workflows/core-release.yml) and post-release checks cover Core only.

## Proposed release policy for initiative #1

The owner requires every release to stay below 1.0.0 through completion of #1. Require a later explicit decision for 1.0.0. Use a product version plus a locked manifest of exact component versions and digests. Change the version of every changed package, update dependent pins, and reject different bytes under any existing package version. Keep unchanged components by verified digest. Reserve 0.3.0 as a proposal pending a collision check. Use 0.3.0rc1, rc2 and so on for candidate packages, 0.3.1 for fixes and 0.4.0 for the next capability milestone. Rebuild and verify the final version before publication. Enforce the major-zero check in build, promotion and publishing.

After every epic, require a private candidate or a verified unchanged artifact record for documentation-only changes. Bind the landed SHA, tree, locks, tools, dependencies, CI, review and target OS to the build. Compare a second clean build on an independent runner. Verify the publisher using separately enrolled trust. Qualify all entry points, installed payload, refusal, process restart and rollback outside source trees. Require a signed receipt in the epic closeout and report any deployment lag separately. Make post-close promotion idempotent by source and digest. Never rebuild from a moving branch.

Stage beside the prior global build. Switch a single user-level launcher pointer only after successful checks, drain active users, verify a fresh process against the intended digest and restore the previous pointer on failure. Preserve the separate Usage service and other project pins. A new global installation makes a version available. Advance AITM's own pin under recorded approval between deliveries, leaving existing sessions on their governing release. Until M03 delivers safe selection, keep the installations side by side and verify the target explicitly.

Group public drops by independently usable outcomes, with private candidates after every epic. Proposed milestones follow the accepted roadmap dependencies.

| Scope | Publication decision |
| --- | --- |
| Self-adoption and M03 | Private only until installed identity, isolation and recovery are proven |
| M04–M05 | First public candidate after clean clone setup and complete local Git delivery |
| M06–M08 | Migration, stable identity and installed viewer |
| M09–M11 | Existing-project adoption and optional GitHub synchronization |
| M12–M15 | Policy evolution, collaboration and coordinated upgrades |

Require clean-machine platform tests, independent download and install from staged assets, compatibility notes, private-data review, trusted provenance, recovery instructions and explicit publication approval. After publication verify the public download independently. Preserve old assets and repair with a new version. No publication or global switch follows from this investigation.
