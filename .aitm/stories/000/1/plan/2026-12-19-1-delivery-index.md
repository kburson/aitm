# #1 · Installation roadmap and delivery order

[Specification](../design/2026-12-19-1-installation-design.md) · [Implementation plan](2026-12-19-1-installation.md) · [Opus 5.5 review history](reviews/2026-12-19-1-installation.md) · [Project 24](https://github.com/users/kburson/projects/24)

## Current entry point

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md). #1171 at 345 is active before M03. The installation subtotal and its internal dependencies are unchanged. Product siblings at 465 and 495 sit outside that subtotal.

## Historical starting gate · #1249

**Keep [#1249](https://github.com/kburson/aitm/issues/1249) in Dev under [#1243](https://github.com/kburson/aitm/issues/1243).** Start with the owner's decision on an independent fresh private qualification pilot. The original pilot remains held, with no authorization to replace it, change its policy or resume it. A refusal holds the gate. The plan separates Q1–Q8 (27h) from F1–F5 (14h), all at most 4h per session. This remaining-work forecast is separate from the historical 8h #1249 estimate, the #1243 rollup and new MVP totals. Re-estimate before pickup. Activation requires a separate grant and renewed inputs after this publication.

Verify the epic missing-child and leaf spurious-descendant cases separately. No negative case may reach Done or duplicate an effect. The original #1243 acceptance contract governs. Complete #1249 then #1243 manually before releasing further work.

The pre-hydration legacy dashboard at 5c6526b91 recognizes the state name `develop` and flags the existing `dev` records on #1243 and #1249. Both remain in Dev. Include that difference in F1. Do not generate replacement transitions to satisfy a report.

## Review queue

13 sibling epics and 71 leaf stories, 280 implementation agent-hours. Epic hours sum their leaves. Each epic requires the #1243 gate directly or through earlier releases. Within an epic take children left to right after parent admission. All new records are Backlog. No Actual or runtime acceptance is implied. The [current product order](2026-12-19-1-product-ranks.md) supersedes the rank values in the reviewed plan. MVPs follow #1240 at 340 and precede #1238 at 480.

| Rank | Epic | Priority | Hours | Direct prerequisites | Stories in order |
|---:|---|---|---:|---|---|
| 350 | [#1260](https://github.com/kburson/aitm/issues/1260) M03 · Select verified private releases per project | P2 | 24 | [#1243](https://github.com/kburson/aitm/issues/1243) | [#1261](https://github.com/kburson/aitm/issues/1261) · [#1262](https://github.com/kburson/aitm/issues/1262) · [#1263](https://github.com/kburson/aitm/issues/1263) · [#1264](https://github.com/kburson/aitm/issues/1264) · [#1265](https://github.com/kburson/aitm/issues/1265) · [#1266](https://github.com/kburson/aitm/issues/1266) |
| 360 | [#1267](https://github.com/kburson/aitm/issues/1267) M04 · Bootstrap a configured clone through any supported agent | P2 | 24 | [#1260](https://github.com/kburson/aitm/issues/1260) | [#1268](https://github.com/kburson/aitm/issues/1268) · [#1269](https://github.com/kburson/aitm/issues/1269) · [#1270](https://github.com/kburson/aitm/issues/1270) · [#1271](https://github.com/kburson/aitm/issues/1271) · [#1272](https://github.com/kburson/aitm/issues/1272) · [#1273](https://github.com/kburson/aitm/issues/1273) |
| 370 | [#1274](https://github.com/kburson/aitm/issues/1274) M05 · Deliver a local epic and story with Git alone | P2 | 28 | [#1267](https://github.com/kburson/aitm/issues/1267) | [#1275](https://github.com/kburson/aitm/issues/1275) · [#1276](https://github.com/kburson/aitm/issues/1276) · [#1277](https://github.com/kburson/aitm/issues/1277) · [#1278](https://github.com/kburson/aitm/issues/1278) · [#1279](https://github.com/kburson/aitm/issues/1279) · [#1280](https://github.com/kburson/aitm/issues/1280) · [#1281](https://github.com/kburson/aitm/issues/1281) |
| 380 | [#1282](https://github.com/kburson/aitm/issues/1282) M06 · Convert legacy layouts without losing history | P2 | 20 | [#1274](https://github.com/kburson/aitm/issues/1274) | [#1283](https://github.com/kburson/aitm/issues/1283) · [#1284](https://github.com/kburson/aitm/issues/1284) · [#1285](https://github.com/kburson/aitm/issues/1285) · [#1286](https://github.com/kburson/aitm/issues/1286) · [#1287](https://github.com/kburson/aitm/issues/1287) |
| 390 | [#1288](https://github.com/kburson/aitm/issues/1288) M07 · Keep permanent story IDs across providers | P2 | 16 | [#1274](https://github.com/kburson/aitm/issues/1274) | [#1289](https://github.com/kburson/aitm/issues/1289) · [#1290](https://github.com/kburson/aitm/issues/1290) · [#1291](https://github.com/kburson/aitm/issues/1291) · [#1292](https://github.com/kburson/aitm/issues/1292) |
| 400 | [#1293](https://github.com/kburson/aitm/issues/1293) M08 · Open the installed viewer for the current project | P2 | 19 | [#1274](https://github.com/kburson/aitm/issues/1274) | [#1294](https://github.com/kburson/aitm/issues/1294) · [#1295](https://github.com/kburson/aitm/issues/1295) · [#1296](https://github.com/kburson/aitm/issues/1296) · [#1297](https://github.com/kburson/aitm/issues/1297) · [#1298](https://github.com/kburson/aitm/issues/1298) |
| 410 | [#1299](https://github.com/kburson/aitm/issues/1299) M09 · Preview adoption of an existing project before writing | P3 | 19 | [#1288](https://github.com/kburson/aitm/issues/1288) | [#1300](https://github.com/kburson/aitm/issues/1300) · [#1301](https://github.com/kburson/aitm/issues/1301) · [#1302](https://github.com/kburson/aitm/issues/1302) · [#1303](https://github.com/kburson/aitm/issues/1303) · [#1304](https://github.com/kburson/aitm/issues/1304) |
| 420 | [#1305](https://github.com/kburson/aitm/issues/1305) M10 · Adopt historical and in-flight work with defensible evidence | P3 | 28 | [#1299](https://github.com/kburson/aitm/issues/1299) | [#1306](https://github.com/kburson/aitm/issues/1306) · [#1307](https://github.com/kburson/aitm/issues/1307) · [#1308](https://github.com/kburson/aitm/issues/1308) · [#1309](https://github.com/kburson/aitm/issues/1309) · [#1310](https://github.com/kburson/aitm/issues/1310) · [#1311](https://github.com/kburson/aitm/issues/1311) · [#1312](https://github.com/kburson/aitm/issues/1312) |
| 430 | [#1313](https://github.com/kburson/aitm/issues/1313) M11 · Synchronize an optional GitHub backlog safely | P3 | 20 | [#1305](https://github.com/kburson/aitm/issues/1305) | [#1314](https://github.com/kburson/aitm/issues/1314) · [#1315](https://github.com/kburson/aitm/issues/1315) · [#1316](https://github.com/kburson/aitm/issues/1316) · [#1317](https://github.com/kburson/aitm/issues/1317) · [#1318](https://github.com/kburson/aitm/issues/1318) |
| 440 | [#1319](https://github.com/kburson/aitm/issues/1319) M12 · Version committed governance and explain its impact | P3 | 20 | [#1267](https://github.com/kburson/aitm/issues/1267) | [#1320](https://github.com/kburson/aitm/issues/1320) · [#1321](https://github.com/kburson/aitm/issues/1321) · [#1322](https://github.com/kburson/aitm/issues/1322) · [#1323](https://github.com/kburson/aitm/issues/1323) · [#1324](https://github.com/kburson/aitm/issues/1324) |
| 450 | [#1325](https://github.com/kburson/aitm/issues/1325) M13 · Reconcile active stories and supplement history | P3 | 20 | [#1319](https://github.com/kburson/aitm/issues/1319), [#1305](https://github.com/kburson/aitm/issues/1305) | [#1326](https://github.com/kburson/aitm/issues/1326) · [#1327](https://github.com/kburson/aitm/issues/1327) · [#1328](https://github.com/kburson/aitm/issues/1328) · [#1329](https://github.com/kburson/aitm/issues/1329) · [#1330](https://github.com/kburson/aitm/issues/1330) |
| 460 | [#1331](https://github.com/kburson/aitm/issues/1331) M14 · Collaborate across providers without vendor preferences | P3 | 23 | [#1267](https://github.com/kburson/aitm/issues/1267) | [#1332](https://github.com/kburson/aitm/issues/1332) · [#1333](https://github.com/kburson/aitm/issues/1333) · [#1334](https://github.com/kburson/aitm/issues/1334) · [#1335](https://github.com/kburson/aitm/issues/1335) · [#1336](https://github.com/kburson/aitm/issues/1336) · [#1337](https://github.com/kburson/aitm/issues/1337) |
| 470 | [#1338](https://github.com/kburson/aitm/issues/1338) M15 · Coordinate approved upgrades across selected projects | P3 | 19 | [#1325](https://github.com/kburson/aitm/issues/1325), [#1282](https://github.com/kburson/aitm/issues/1282) | [#1339](https://github.com/kburson/aitm/issues/1339) · [#1340](https://github.com/kburson/aitm/issues/1340) · [#1341](https://github.com/kburson/aitm/issues/1341) · [#1342](https://github.com/kburson/aitm/issues/1342) · [#1343](https://github.com/kburson/aitm/issues/1343) |

## Pickup details from final review

- M03.1 refuses unknown release or bootstrap schemas.
- M04.6 demonstrates safe restoration and equivalent reset independently. Semantic changes without a validated impact path remain held.
- M12.2 links a revert to the prior equivalent revision while retaining its new sequence.
- M15.3 records the explicit scope and independent review of each pin proposal.

## Planning and GitHub cross-check

Verified GitHub issue identity, state, title, body, parent, direct blockers, Blocked-By text and Project 24 item, status, priority, rank, size and estimate. Each planning record links its issue. Ranks are scoped to the parent.

| Plan | GitHub | Planning | Parent | Rank | Hours |
|---|---|---|---|---:|---:|
| M03 | [#1260](https://github.com/kburson/aitm/issues/1260) | [[Epic] M03 · Select verified private releases per project](../../../012/1260/story.md) | #1 | 350 | 24 |
| M03.1 | [#1261](https://github.com/kburson/aitm/issues/1261) | [M03.1 · Resolve the committed release manifest](../../../012/1261/story.md) | #1260 | 10 | 4 |
| M03.2 | [#1262](https://github.com/kburson/aitm/issues/1262) | [M03.2 · Verify private release bundles before extraction](../../../012/1262/story.md) | #1260 | 20 | 4 |
| M03.3 | [#1263](https://github.com/kburson/aitm/issues/1263) | [M03.3 · Install side by side with atomic recovery](../../../012/1263/story.md) | #1260 | 30 | 4 |
| M03.4 | [#1264](https://github.com/kburson/aitm/issues/1264) | [M03.4 · Dispatch the matching binary from a minimal launcher](../../../012/1264/story.md) | #1260 | 40 | 4 |
| M03.5 | [#1265](https://github.com/kburson/aitm/issues/1265) | [M03.5 · Explain missing versions and require acquisition consent](../../../012/1265/story.md) | #1260 | 50 | 4 |
| M03.6 | [#1266](https://github.com/kburson/aitm/issues/1266) | [M03.6 · Prove release parity across entry points](../../../012/1266/story.md) | #1260 | 60 | 4 |
| M04 | [#1267](https://github.com/kburson/aitm/issues/1267) | [[Epic] M04 · Bootstrap a configured clone through any supported agent](../../../012/1267/story.md) | #1 | 360 | 24 |
| M04.1 | [#1268](https://github.com/kburson/aitm/issues/1268) | [M04.1 · Ship immutable configuration templates](../../../012/1268/story.md) | #1267 | 10 | 4 |
| M04.2 | [#1269](https://github.com/kburson/aitm/issues/1269) | [M04.2 · Select one committed project layout](../../../012/1269/story.md) | #1267 | 20 | 4 |
| M04.3 | [#1270](https://github.com/kburson/aitm/issues/1270) | [M04.3 · Initialize tracked configuration without overwriting work](../../../012/1270/story.md) | #1267 | 30 | 4 |
| M04.4 | [#1271](https://github.com/kburson/aitm/issues/1271) | [M04.4 · Maintain agent discovery references](../../../012/1271/story.md) | #1267 | 40 | 4 |
| M04.5 | [#1272](https://github.com/kburson/aitm/issues/1272) | [M04.5 · Bind hooks safely in a fresh clone](../../../012/1272/story.md) | #1267 | 50 | 4 |
| M04.6 | [#1273](https://github.com/kburson/aitm/issues/1273) | [M04.6 · Preview reset and restore user settings](../../../012/1273/story.md) | #1267 | 60 | 4 |
| M05 | [#1274](https://github.com/kburson/aitm/issues/1274) | [[Epic] M05 · Deliver a local epic and story with Git alone](../../../012/1274/story.md) | #1 | 370 | 28 |
| M05.1 | [#1275](https://github.com/kburson/aitm/issues/1275) | [M05.1 · Create and bind an independent planning root](../../../012/1275/story.md) | #1274 | 10 | 4 |
| M05.2 | [#1276](https://github.com/kburson/aitm/issues/1276) | [M05.2 · Enforce separate source and backlog namespaces](../../../012/1276/story.md) | #1274 | 20 | 4 |
| M05.3 | [#1277](https://github.com/kburson/aitm/issues/1277) | [M05.3 · Serialize local publication and restore interrupted writes](../../../012/1277/story.md) | #1274 | 30 | 4 |
| M05.4 | [#1278](https://github.com/kburson/aitm/issues/1278) | [M05.4 · Issue a local epic and child through Core](../../../012/1278/story.md) | #1274 | 40 | 4 |
| M05.5 | [#1279](https://github.com/kburson/aitm/issues/1279) | [M05.5 · Verify local integration against the literal target](../../../012/1279/story.md) | #1274 | 50 | 4 |
| M05.6 | [#1280](https://github.com/kburson/aitm/issues/1280) | [M05.6 · Close and read back a fully local delivery](../../../012/1280/story.md) | #1274 | 60 | 4 |
| M05.7 | [#1281](https://github.com/kburson/aitm/issues/1281) | [M05.7 · Verify shared planning protection before writes](../../../012/1281/story.md) | #1274 | 70 | 4 |
| M06 | [#1282](https://github.com/kburson/aitm/issues/1282) | [[Epic] M06 · Convert legacy layouts without losing history](../../../012/1282/story.md) | #1 | 380 | 20 |
| M06.1 | [#1283](https://github.com/kburson/aitm/issues/1283) | [M06.1 · Inventory legacy paths and pinned evidence](../../../012/1283/story.md) | #1282 | 10 | 4 |
| M06.2 | [#1284](https://github.com/kburson/aitm/issues/1284) | [M06.2 · Build a read-only versioned path resolver](../../../012/1284/story.md) | #1282 | 20 | 4 |
| M06.3 | [#1285](https://github.com/kburson/aitm/issues/1285) | [M06.3 · Prepare approved conversion and restore manifests](../../../012/1285/story.md) | #1282 | 30 | 4 |
| M06.4 | [#1286](https://github.com/kburson/aitm/issues/1286) | [M06.4 · Publish fenced layout conversion](../../../012/1286/story.md) | #1282 | 40 | 4 |
| M06.5 | [#1287](https://github.com/kburson/aitm/issues/1287) | [M06.5 · Certify all readers before releasing the fence](../../../012/1287/story.md) | #1282 | 50 | 4 |
| M07 | [#1288](https://github.com/kburson/aitm/issues/1288) | [[Epic] M07 · Keep permanent story IDs across providers](../../../012/1288/story.md) | #1 | 390 | 16 |
| M07.1 | [#1289](https://github.com/kburson/aitm/issues/1289) | [M07.1 · Reserve historical numbers and gaps](../../../012/1289/story.md) | #1288 | 10 | 4 |
| M07.2 | [#1290](https://github.com/kburson/aitm/issues/1290) | [M07.2 · Allocate permanent IDs at the authoritative tip](../../../012/1290/story.md) | #1288 | 20 | 4 |
| M07.3 | [#1291](https://github.com/kburson/aitm/issues/1291) | [M07.3 · Maintain scoped external identity history](../../../012/1291/story.md) | #1288 | 30 | 4 |
| M07.4 | [#1292](https://github.com/kburson/aitm/issues/1292) | [M07.4 · Resolve relationships and metrics by internal ID](../../../012/1292/story.md) | #1288 | 40 | 4 |
| M08 | [#1293](https://github.com/kburson/aitm/issues/1293) | [[Epic] M08 · Open the installed viewer for the current project](../../../012/1293/story.md) | #1 | 400 | 19 |
| M08.1 | [#1294](https://github.com/kburson/aitm/issues/1294) | [M08.1 · Read consistent planning snapshots without checkout](../../../012/1294/story.md) | #1293 | 10 | 4 |
| M08.2 | [#1295](https://github.com/kburson/aitm/issues/1295) | [M08.2 · Package matching viewer assets in the private release](../../../012/1295/story.md) | #1293 | 20 | 4 |
| M08.3 | [#1296](https://github.com/kburson/aitm/issues/1296) | [M08.3 · Isolate project browser sessions](../../../012/1296/story.md) | #1293 | 30 | 4 |
| M08.4 | [#1297](https://github.com/kburson/aitm/issues/1297) | [M08.4 · Open or reuse the correct viewer conversationally](../../../012/1297/story.md) | #1293 | 40 | 3 |
| M08.5 | [#1298](https://github.com/kburson/aitm/issues/1298) | [M08.5 · Share filtered snapshot context with the agent](../../../012/1298/story.md) | #1293 | 50 | 4 |
| M09 | [#1299](https://github.com/kburson/aitm/issues/1299) | [[Epic] M09 · Preview adoption of an existing project before writing](../../../012/1299/story.md) | #1 | 410 | 19 |
| M09.1 | [#1300](https://github.com/kburson/aitm/issues/1300) | [M09.1 · Inventory local activity and protections read-only](../../../013/1300/story.md) | #1299 | 10 | 4 |
| M09.2 | [#1301](https://github.com/kburson/aitm/issues/1301) | [M09.2 · Inventory authorized GitHub history without mutation](../../../013/1301/story.md) | #1299 | 20 | 4 |
| M09.3 | [#1302](https://github.com/kburson/aitm/issues/1302) | [M09.3 · Compare history scopes and identity risks](../../../013/1302/story.md) | #1299 | 30 | 3 |
| M09.4 | [#1303](https://github.com/kburson/aitm/issues/1303) | [M09.4 · Walk the owner through workflow and field choices](../../../013/1303/story.md) | #1299 | 40 | 4 |
| M09.5 | [#1304](https://github.com/kburson/aitm/issues/1304) | [M09.5 · Seal an adoption preview with recovery steps](../../../013/1304/story.md) | #1299 | 50 | 4 |
| M10 | [#1305](https://github.com/kburson/aitm/issues/1305) | [[Epic] M10 · Adopt historical and in-flight work with defensible evidence](../../../013/1305/story.md) | #1 | 420 | 28 |
| M10.1 | [#1306](https://github.com/kburson/aitm/issues/1306) | [M10.1 · Validate a frozen adoption batch before mutation](../../../013/1306/story.md) | #1305 | 10 | 4 |
| M10.2 | [#1307](https://github.com/kburson/aitm/issues/1307) | [M10.2 · Capture the immutable adoption boundary](../../../013/1307/story.md) | #1305 | 20 | 4 |
| M10.3 | [#1308](https://github.com/kburson/aitm/issues/1308) | [M10.3 · Import historical closure without reopening](../../../013/1308/story.md) | #1305 | 30 | 4 |
| M10.4 | [#1309](https://github.com/kburson/aitm/issues/1309) | [M10.4 · Bind active work to its observed state](../../../013/1309/story.md) | #1305 | 40 | 4 |
| M10.5 | [#1310](https://github.com/kburson/aitm/issues/1310) | [M10.5 · Credit qualifying prior reviews only](../../../013/1310/story.md) | #1305 | 50 | 4 |
| M10.6 | [#1311](https://github.com/kburson/aitm/issues/1311) | [M10.6 · Handle historical data gaps in guards and reports](../../../013/1311/story.md) | #1305 | 60 | 4 |
| M10.7 | [#1312](https://github.com/kburson/aitm/issues/1312) | [M10.7 · Recover and audit an interrupted adoption](../../../013/1312/story.md) | #1305 | 70 | 4 |
| M11 | [#1313](https://github.com/kburson/aitm/issues/1313) | [[Epic] M11 · Synchronize an optional GitHub backlog safely](../../../013/1313/story.md) | #1 | 430 | 20 |
| M11.1 | [#1314](https://github.com/kburson/aitm/issues/1314) | [M11.1 · Bind approved projection fields to stable identities](../../../013/1314/story.md) | #1313 | 10 | 4 |
| M11.2 | [#1315](https://github.com/kburson/aitm/issues/1315) | [M11.2 · Deliver durable projections with independent readback](../../../013/1315/story.md) | #1313 | 20 | 4 |
| M11.3 | [#1316](https://github.com/kburson/aitm/issues/1316) | [M11.3 · Explain drift and restore a selected projection](../../../013/1316/story.md) | #1313 | 30 | 4 |
| M11.4 | [#1317](https://github.com/kburson/aitm/issues/1317) | [M11.4 · Adopt validated external changes into planning](../../../013/1317/story.md) | #1313 | 40 | 4 |
| M11.5 | [#1318](https://github.com/kburson/aitm/issues/1318) | [M11.5 · Detach and rebind without losing mappings](../../../013/1318/story.md) | #1313 | 50 | 4 |
| M12 | [#1319](https://github.com/kburson/aitm/issues/1319) | [[Epic] M12 · Version committed governance and explain its impact](../../../013/1319/story.md) | #1 | 440 | 20 |
| M12.1 | [#1320](https://github.com/kburson/aitm/issues/1320) | [M12.1 · Fingerprint effective configuration inputs](../../../013/1320/story.md) | #1319 | 10 | 4 |
| M12.2 | [#1321](https://github.com/kburson/aitm/issues/1321) | [M12.2 · Register accepted configuration revisions once](../../../013/1321/story.md) | #1319 | 20 | 4 |
| M12.3 | [#1322](https://github.com/kburson/aitm/issues/1322) | [M12.3 · Stamp operations and detect outdated clients](../../../013/1322/story.md) | #1319 | 30 | 4 |
| M12.4 | [#1323](https://github.com/kburson/aitm/issues/1323) | [M12.4 · Classify changes by affected evidence](../../../013/1323/story.md) | #1319 | 40 | 4 |
| M12.5 | [#1324](https://github.com/kburson/aitm/issues/1324) | [M12.5 · Present an impact report before adoption](../../../013/1324/story.md) | #1319 | 50 | 4 |
| M13 | [#1325](https://github.com/kburson/aitm/issues/1325) | [[Epic] M13 · Reconcile active stories and supplement history](../../../013/1325/story.md) | #1 | 450 | 20 |
| M13.1 | [#1326](https://github.com/kburson/aitm/issues/1326) | [M13.1 · Classify story readiness at the adoption boundary](../../../013/1326/story.md) | #1325 | 10 | 4 |
| M13.2 | [#1327](https://github.com/kburson/aitm/issues/1327) | [M13.2 · Preserve unrelated approvals while renewing proof](../../../013/1327/story.md) | #1325 | 20 | 4 |
| M13.3 | [#1328](https://github.com/kburson/aitm/issues/1328) | [M13.3 · Handle removed states through authorized routes](../../../013/1328/story.md) | #1325 | 30 | 4 |
| M13.4 | [#1329](https://github.com/kburson/aitm/issues/1329) | [M13.4 · Resume incremental validation across competing changes](../../../013/1329/story.md) | #1325 | 40 | 4 |
| M13.5 | [#1330](https://github.com/kburson/aitm/issues/1330) | [M13.5 · Supplement closed records without changing verdicts](../../../013/1330/story.md) | #1325 | 50 | 4 |
| M14 | [#1331](https://github.com/kburson/aitm/issues/1331) | [[Epic] M14 · Collaborate across providers without vendor preferences](../../../013/1331/story.md) | #1 | 460 | 23 |
| M14.1 | [#1332](https://github.com/kburson/aitm/issues/1332) | [M14.1 · Resolve private preferences without altering policy](../../../013/1332/story.md) | #1331 | 10 | 3 |
| M14.2 | [#1333](https://github.com/kburson/aitm/issues/1333) | [M14.2 · Discover providers through user introductions](../../../013/1333/story.md) | #1331 | 20 | 4 |
| M14.3 | [#1334](https://github.com/kburson/aitm/issues/1334) | [M14.3 · Record actual participation and model usage](../../../013/1334/story.md) | #1331 | 30 | 4 |
| M14.4 | [#1335](https://github.com/kburson/aitm/issues/1335) | [M14.4 · Enforce independent review eligibility](../../../013/1335/story.md) | #1331 | 40 | 4 |
| M14.5 | [#1336](https://github.com/kburson/aitm/issues/1336) | [M14.5 · Support named collaboration and waiting reviewers](../../../013/1336/story.md) | #1331 | 50 | 4 |
| M14.6 | [#1337](https://github.com/kburson/aitm/issues/1337) | [M14.6 · Select eligible unattended collaborators reproducibly](../../../013/1337/story.md) | #1331 | 60 | 4 |
| M15 | [#1338](https://github.com/kburson/aitm/issues/1338) | [[Epic] M15 · Coordinate approved upgrades across selected projects](../../../013/1338/story.md) | #1 | 470 | 19 |
| M15.1 | [#1339](https://github.com/kburson/aitm/issues/1339) | [M15.1 · Inventory an explicit upgrade set](../../../013/1339/story.md) | #1338 | 10 | 3 |
| M15.2 | [#1340](https://github.com/kburson/aitm/issues/1340) | [M15.2 · Compare release compatibility per repository](../../../013/1340/story.md) | #1338 | 20 | 4 |
| M15.3 | [#1341](https://github.com/kburson/aitm/issues/1341) | [M15.3 · Approve individual pin and migration proposals](../../../013/1341/story.md) | #1338 | 30 | 4 |
| M15.4 | [#1342](https://github.com/kburson/aitm/issues/1342) | [M15.4 · Apply reviewed upgrades independently](../../../013/1342/story.md) | #1338 | 40 | 4 |
| M15.5 | [#1343](https://github.com/kburson/aitm/issues/1343) | [M15.5 · Report and resume partial group upgrades](../../../013/1343/story.md) | #1338 | 50 | 4 |
