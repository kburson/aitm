# #1414 · Installed evidence and controls

[PR #1417](https://github.com/kburson/aitm/pull/1417) · head 2b0ef076f06e0acf036935954698d42ca255813c · tree 4fdc50500409c254e93329a3cee4592129cfb039 · base trunk 19a817cc48048c13ca3826cc84cc159720dc619c. [Authenticated CI](verified-1417.json) verified the tested merge b36fae8d5cdbf1d3a59f1be5401e1054eb813e04 against both parents and the exact tree. [Jobs](checks-1417.json). Story integration: 591/10639 (5.56%). No credit for skips.

Offline SHA-256 · GitHub 8ad50e9dd8149f8ca61551acd49c90bdd9e4db7e73399781a51ffa0b0a2fd36a · Core f60a177c36c1adfdcae9340fc1037cd99b11467b694dbf37b0ff1616f5b208da · private replay 851a8ba6cfa295dde43df30c979a7075f4e4ee50e26faabdf4e5d9598608e111.

Baseline 348 passed. Initial provisioning tests failed on the missing module. A subsequent repeat-send control reproduced duplicate draft dispatch. Admission now excludes previously sent claims and consumes each eligible effect once before transport. Ruff, formatting and the external call guard passed. 382 provider tests passed including 104 compatibility and 278 current-Core tests. Provisioning covered 134/135 statements and 34/34 branches. Provider totals 94.27% statements and 85.25% branches. 5,203 unchanged Core units passed.

Four private non-editable wheel scenarios passed through installed Core managed dispatch against simulated storage and a controlled host. Normal creation and separate losses of branch and draft replies each produced one branch and one draft. Repeat create after loss was refused. Two cold reconciliations verified the completed resource. Foreign PR identity and refused branch creation stayed pending without resend. No live mutation or full CLI claim.

## Handoff to #1176

Require operator authorization, authenticated independent creation records and host enforcement of ownership, stop and grant conditions at mutation. No live transport is supplied. Preserve the #1412 autonomous landing refusal. No production or global change.
