# #1415 · Installed evidence and controls

[PR #1418](https://github.com/kburson/aitm/pull/1418) · head 2808665443d1784a4caac4598360307026510496 · tree 4c151ca4f6acd2510f0556eaffbca852098630db · base trunk 195a28f239ab671d6bd342df3f09723ca07dd545. [Authenticated CI](verified-1418.json) verified the tested merge 3e0021ec032e3562fa0e11ea79be6c3d70681328 against both parents and the exact tree. [Jobs](checks-1418.json). Story integration: 591/10639 (5.56%). No credit for skips.

Offline SHA-256 · GitHub ee1e13fddff5fc956a3e1c691c293d5b4a7a75356ee65ef2e179e10150c976ac · Core f60a177c36c1adfdcae9340fc1037cd99b11467b694dbf37b0ff1616f5b208da · private replay 8fdc30bb326f3fab407e9668a949bc2b93d2adbffeff91684df5a58c585d933d.

Baseline 388 tests passed. All 18 initial new cases failed on missing retirement adapter. Corrected serialization of the delivered proof using its schema alias and fixed the moved-source fixture to use a different OID. Added direct outstanding replay and wrong custody controls. Ruff, formatting and external call guard passed. 408 provider tests passed including 104 compatibility and 304 current-Core tests. Retirement covered 132/134 statements and 30/30 branches. Provider totals 94.48% statements and 85.94% branches.

The external pytest launcher asserted both imports from private non-editable wheels and ran 20 retirement cases on the simulated Core store with a controlled host. These cover installed dispatch, abandoned, already-closed and delivered PRs, partial close, separate losses after both effects, malformed send response, absence without evidence, journal mismatch, foreign work and source movement or re-creation. Re-read completed custody without further sends. Tested stale grants and explicit scope exclusions.

## Handoff to #1176

Supply real operator and terminal authority, exact atomic conditional transport, independent journal and live evidence, including uninterrupted ownership and absence. No full CLI or live mutation claim. Preserve the #1412 autonomous landing refusal and all production gates. No global installation change.

Core unit coverage was unchanged at 86.90% statements and 78.81% branches with 5,203 tests passing.
