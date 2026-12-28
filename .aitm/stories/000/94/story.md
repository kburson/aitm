---
{
  "blocked-by": [
    93
  ],
  "blocking": [
    95
  ],
  "children": [],
  "estimate": {
    "agent_hours": 4.0,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "design/design.md",
    "draft.md",
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/launch-health-recovery-jit.md",
    "plan/launch-health-recovery-pickup-review.md",
    "plan/pickup-review.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 94,
  "issue": "https://github.com/kburson/aitm/issues/94",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U09] LaunchAgent install, upgrade and restore",
  "trips": []
}
---

# [Usage U09] LaunchAgent install, upgrade and restore

[Issue](https://github.com/kburson/aitm/issues/94)

[GitHub issue](https://github.com/kburson/aitm/issues/94) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#93](../93/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/{install,backup,cli}.py`, `tests/test_install.py`.

**Contract** `install_agent(project: Registration, executable: Path, launchctl: LaunchControl) -> InstallReceipt`, `backup(ledger: Ledger, destination: Path) -> BackupReceipt`, and `restore(source: Path, destination: Path, expected: LedgerIdentity) -> RestoreReceipt`. Plan and apply explicit install, stop and upgrade actions. Build the dedicated environment under `versions/<version>-<wheel-digest>/` from a verified wheel and a pinned absolute Python 3.13+ interpreter. Create the venv first and install the exact wheel without runtime dependency resolution. Keep the prior environment beside it through successful upgrade and receipt verification. Prune only inactive, explicitly selected versions with a retained recovery wheel and backup. Set RunAtLoad and KeepAlive. Set plist ProgramArguments to `[<absolute-aitm-usage>, "--project", <absolute-state-dir>, "service", "run"]`. Upgrade backs up state before activation and restores the previous compatible service registration on failure. Restore only into a stopped target under the same writer lock and replace state atomically after validation. Validate absolute paths, ownership and installed version. Use the SQLite backup API and capture the associated private pseudonym key in the same protected backup bundle. Verify project/key identity before restore. Preserve ledger and key when stopping or uninstalling.

- [ ] Write `test_owned_launchagent_and_recoverable_upgrade` with a fake launchctl and temporary state. Check correct plist paths, RunAtLoad, KeepAlive and 15-second polling, idempotent install, failure before activation and failure of the new launch leaving the prior service recoverable, stop and uninstall preserving data, wrong-key and wrong-project restore refusal, and stable pseudonyms and same-cutoff export parity after a supported restore with the backed-up key. Use two side-by-side wheel environments to verify rollback restores the previous plist path after a failed new launch. Scan the protected backup bundle bytes except the known secret key for canaries. V1 supports same-schema version changes and refuses other schema versions before mutation.
- [ ] Run `test_install.py` to show failure, implement installation and backup operations, then pass leaf verification.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Launch health producer amendment under review](../83/plan/usage-capture-launch-health-replan.md). The #94 source candidate is preserved pending exact process-attribution proof.

[Reviewed launch health recovery pickup](plan/launch-health-recovery-jit.md) · [Independent acceptance](plan/launch-health-recovery-pickup-review.md). The rejected original candidate remains preserved.

[Source verification and independent review](plan/source-review.md). Staged for the reviewed #83 integration. Delivery evidence is recorded when the package lands.

Protected source and project Mac activation verified. [Qualified activation receipt](../83/attachments/activation-receipt.json) SHA-256 `9ec31a4f320a6a36eed2bde0970697444db5bdf6cff4eefbef80c75a7b4d5062`. The production service and ledger remain active.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{
  "decomposition": {
    "agent_hours": 4.0,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  }
}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

