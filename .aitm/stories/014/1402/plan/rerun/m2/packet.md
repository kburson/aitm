# #1402 M2 · One public synthetic parent through recovery and acknowledgement

Run bash stage 2 s2 as in M1 with these additional drivers in D/lab/m2. Same installed build, fresh disconnected directories for each trial. Setup.py and ignore are byte copies of the #1447 test fixture from the frozen planning input. They seed a new Git store, random installation, epic draft and prepared intent. Files a and b with binding, board and receipt suffixes are synthetic test outputs, not inputs to reuse. Generate fresh keys each time. Use a fixture clock before Unix 1800000000 for the reader. The writer uses injected time 1799999999. Real permissions, authenticated host transport and concurrent writers remain untested.

In each trial M1 repeated with the same receipts, both report digests, 52 protections and mandatory refusal. Expected and observed for M2 on a single continuous store per trial were one committed claim, one POST and issue 1, timeout and pending code 5, hidden and duplicate holds at unchanged records tip, then exact list and detail recovery with verified publication and the Backlog action still pending. Four independent installed CLI processes share the same policy, prepared intent, claim digest, server and Git refs. The synthetic POST persisted before the timeout. Recovery time is the real duration following the recover phase in each log. No second POST. No child or external write.

The installed resume capture supplies the actual binding for issue 1. The test operator synthesizes the board and signs evidence from this binding. No Project send is claimed. Issuer and writer keys are generated separately. Only issuer is trusted and signing keys are inaccessible to subsequent read phases. The reader uses viewer 8, writer 7, immutable evidence checks and denied writer callbacks. The reader phase uses the non-sending DraftIssuer stub with installed BacklogReader and the already published operation. No second issuance fixture. Seven negative cases retain the sole exact pending action. Current signed evidence alone clears it. Stale Owner on the next process restores pending. Six simulated read queries per trial, zero mutations and no further records movement. Local evidence hashes bind the test signatures. Private keys, identity files and raw signature material remain local. The accepted result is a read-time determination, not durable hosted acknowledgement.

Compare.py checks both trials from D using python3 compare.py s2. The lab retains raw synthetic databases and setup diagnostics privately. Times are UTC, with shell real, user and system durations. Each successful driver exits zero before the ending UTC stamp. Embedded CLI exit codes are separate.

## File inventory · SHA256

```
3b5954afb32c50f26fa7ede9106f97647c6bd359cbc1f8aa6ff181461c6d3987  a-1.txt
c69ad323bcb3071c5bd77f932d55f600e5c625f2a05878574c72fba363b91888  a-2.txt
85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2  a-binding.json
4ac79bdd7383bd61ae120a69264491648d6f4e70464e04621f23f7b22200c45a  a-board.json
7f973c06af3927269dae69ec623298ff053e7688bea0061a1e3a2a2c5cfaf46a  a-receipt.json
f21e7033aeed37338fd8e841ad6635bd90becbb3dfd5286af19a7b54dd18ca13  b-1.txt
1d81080d512fd51ed254f49ec0a1dde874f412989c0fc7196121b03daaf46d1a  b-2.txt
f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751  b-binding.json
9583d6af0d05bbad65b49e28b207e097fc8ec430366ebb4a7deb8fdfa8c74df8  b-board.json
5aa448e53604af093b7e9d4fc4a9bc801136eb9c09be72be1870b14d7fa7d5bf  b-receipt.json
3f9f119cd2d5f2842826b65c25dca59bb691a3b63cc135f2f538039d4a569388  compare.py
6c0d5205a81a1189a6fb2095b14774182e25288f3ffe9f3fbab9f4b1e2e0273c  comparison.txt
420a7623aafa64839e4d422bc54a3444a41c1188518be6197999c691e49dd525  ignore
6402b86e7fe87efd959e9aa04f608e8df96eb2d0879b6e7e5bf34ba6667b2a07  phase.py
51fb78c76dd75c35ee8b316f12377920193f83ee00a28195ef8d46a5a2101c51  replay.py
1905dfc0f6dada90017a3de19033e0d8484842343c6ba7d49e5a130773747ce7  run.sh
faad33273978357a22084ecfccf9667eeff60a5b269a2146d956697aaa05c394  setup.py
```

Unchanged earlier driver and expectations in plan/rerun/m1/packet.md SHA256 e73b7450ae9842cb79fbc93134f0aa533c8de2cc41c3e255f1d8eda22260fa68

### a-1.txt (repeated event lines omitted here only)

```
2026-12-25T09:05:33Z
51fd0cc3377778235f019bd168a7033289de3f75 refs/heads/planning
de361838e013d515e5b03465ed770abb936ccf3c refs/heads/trunk
{"expected_build": "de361838e013d515e5b03465ed770abb936ccf3c", "mismatch": "payload inventory"}
stale exit 1 empty stdout
{"build": "de361838e013d515e5b03465ed770abb936ccf3c", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "e9ea62877f449eb1548f9748678fd59bfb6826581f8510c3ff06c1e9587e3a9c", "location": "e7da74964e74abb4346c430e0459d1af381943c99a1adec06f8b90d79d1d1b38", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d"}}
b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb  1ceffa1bd4215a40455e4c72bb43c75fa1520b32.1
b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb  1ceffa1bd4215a40455e4c72bb43c75fa1520b32.2
d32e9e47ac921ce68dbbd678ed948a741b498993e96a502b85aa6122830338ef  51fd0cc3377778235f019bd168a7033289de3f75.1
d32e9e47ac921ce68dbbd678ed948a741b498993e96a502b85aa6122830338ef  51fd0cc3377778235f019bd168a7033289de3f75.2
aitm_core 291 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
aitm_github 24 54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d
1ceffa1bd4215a40455e4c72bb43c75fa1520b32 824 9801 9798 3 52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd cutover blockers 0, injected unsupported-required-legacy-event
51fd0cc3377778235f019bd168a7033289de3f75 829 9849 9846 3 52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd cutover blockers 0, injected unsupported-required-legacy-event
refs unchanged

real	0m24.161s
user	0m22.292s
sys	0m2.648s
2026-12-25T09:05:58Z
```

### a-2.txt

```
2026-12-25T09:05:58Z
initial records 044726f8b93d35eae512d9d8ed728a95d7174cdd
send
create persisted, dropping reply send 1
send 5 unavailable pending None {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 3}
{"after": "33483a026c3bdc9e9887b7012c5b6b14d3e99eac", "approved_sha256": "59cc49d8374e8fdcdb4b235bd030dc5bbe08a6880f377a7393e78bac8e4edab5", "before": "044726f8b93d35eae512d9d8ed728a95d7174cdd", "binding": "37d5fad921366d5bd0a4b45bc4ec80cf7b022ab5a9fb3fc5bfef3dddc1ccdb16", "code": 5, "counts": {"claims": 1, "issues": 1, "reads": 3, "requests": 1}, "issue": null, "local": "unavailable", "phase": "send", "pid": 96883, "policy": "444814de5e2ce76857cb226b36b8f1c7af9d5f1b909e4575d1cb7c048e0eb9b1", "publication": "pending"}

real	0m30.158s
user	0m12.968s
sys	0m12.344s
hidden
hidden 5 unavailable pending None {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 4}
{"after": "33483a026c3bdc9e9887b7012c5b6b14d3e99eac", "approved_sha256": "59cc49d8374e8fdcdb4b235bd030dc5bbe08a6880f377a7393e78bac8e4edab5", "before": "33483a026c3bdc9e9887b7012c5b6b14d3e99eac", "binding": "37d5fad921366d5bd0a4b45bc4ec80cf7b022ab5a9fb3fc5bfef3dddc1ccdb16", "code": 5, "counts": {"claims": 1, "issues": 1, "reads": 4, "requests": 1}, "issue": null, "local": "unavailable", "phase": "hidden", "pid": 99204, "policy": "444814de5e2ce76857cb226b36b8f1c7af9d5f1b909e4575d1cb7c048e0eb9b1", "publication": "pending"}

real	0m7.273s
user	0m3.300s
sys	0m2.894s
duplicate
duplicate 5 unavailable pending None {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 5}
{"after": "33483a026c3bdc9e9887b7012c5b6b14d3e99eac", "approved_sha256": "59cc49d8374e8fdcdb4b235bd030dc5bbe08a6880f377a7393e78bac8e4edab5", "before": "33483a026c3bdc9e9887b7012c5b6b14d3e99eac", "binding": "37d5fad921366d5bd0a4b45bc4ec80cf7b022ab5a9fb3fc5bfef3dddc1ccdb16", "code": 5, "counts": {"claims": 1, "issues": 1, "reads": 5, "requests": 1}, "issue": null, "local": "unavailable", "phase": "duplicate", "pid": 99723, "policy": "444814de5e2ce76857cb226b36b8f1c7af9d5f1b909e4575d1cb7c048e0eb9b1", "publication": "pending"}

real	0m7.150s
user	0m3.234s
sys	0m2.818s
recover
recover 0 completed verified 1 {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 7}
{"after": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "approved_sha256": "59cc49d8374e8fdcdb4b235bd030dc5bbe08a6880f377a7393e78bac8e4edab5", "before": "33483a026c3bdc9e9887b7012c5b6b14d3e99eac", "binding": "37d5fad921366d5bd0a4b45bc4ec80cf7b022ab5a9fb3fc5bfef3dddc1ccdb16", "code": 0, "counts": {"claims": 1, "issues": 1, "reads": 7, "requests": 1}, "issue": 1, "local": "completed", "phase": "recover", "pid": 546, "policy": "444814de5e2ce76857cb226b36b8f1c7af9d5f1b909e4575d1cb7c048e0eb9b1", "publication": "verified"}
published pending ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63']
reads [('send', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('send', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('send', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('hidden', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('duplicate', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 2), ('recover', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 1), ('recover', 'repos/example/aitm-m2-524-fixture/issues/1', 1)]

real	0m30.953s
user	0m13.286s
sys	0m12.727s
capture verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] []
eafa4488d0eed1e0014aa2458002825b2fb7b1787728bfe5b660993d0e169ce3 64876d676f69f9bbbc1c624ed6694b021a74c0d22c5c7c407aa5345a1473dc69
substituted verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] ['verify', 'verify', 'verify', 'query']
{"phase": "substituted", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.516s
user	0m4.197s
sys	0m3.831s
stale verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] ['verify', 'verify', 'verify', 'query']
{"phase": "stale", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.535s
user	0m4.211s
sys	0m3.866s
missing verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] []
{"phase": "missing", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 0, "signature_checks": 0, "writes": 0, "evidence_unchanged": true}

real	0m9.544s
user	0m4.181s
sys	0m3.842s
incomplete verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] ['verify', 'verify', 'verify', 'query']
{"phase": "incomplete", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.533s
user	0m4.202s
sys	0m3.831s
writer verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] ['verify']
{"phase": "writer", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 0, "signature_checks": 1, "writes": 0, "evidence_unchanged": true}

real	0m9.501s
user	0m4.189s
sys	0m3.796s
self verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] ['verify', 'verify', 'verify', 'query']
{"phase": "self", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.458s
user	0m4.190s
sys	0m3.803s
digest verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] []
{"phase": "digest", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 0, "signature_checks": 0, "writes": 0, "evidence_unchanged": true}

real	0m9.399s
user	0m4.153s
sys	0m3.771s
accepted verified [] ['verify', 'verify', 'verify', 'query', 'verify']
{"phase": "accepted", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": false, "exact_pending_checked": true, "queries": 1, "signature_checks": 4, "writes": 0, "evidence_unchanged": true}
signed evidence hashes {"allowed": "8a9c4af1194a54017ba10d2a9dff03517eda67bdd4ba81c0ba4b2a1111deb7d0", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "board": "4ac79bdd7383bd61ae120a69264491648d6f4e70464e04621f23f7b22200c45a", "issuer.sig": "9a7c76bd47ece2e81d187b480c8fbdd3e527b965ebd5d867b63fc454a81eeec7", "receipt": "7f973c06af3927269dae69ec623298ff053e7688bea0061a1e3a2a2c5cfaf46a", "server.db": "bd41a45b3cb0fc698f0cfd5b64639d62576b5ca4a9d8f2d1cbe974f273f59c2f", "writer.sig": "4ad781e9a9eebb4b6a5ee6e34793f591ad555bd34bc60cc9830f32918e1d7086", "wrong": "8572c7074451f3387b770aed279c3be80c666db76d822982d67743a533dec8f8", "wrong.sig": "727a30d1466806e65db38491a1cd68152b1f98e77851f8f683a005f81205327d"}

real	0m12.240s
user	0m5.252s
sys	0m5.021s
recheck verified ['project-backlog:fe39acb3c51e4647b38d6d853fc94c63'] ['verify', 'verify', 'verify', 'query']
{"phase": "recheck", "publication": "verified", "tip": "0421cc2ba3bb1471681e5b42eb71c39cfdf7166a", "binding": "85f4227be1194471be9ace3b7a214d81754f6152853767930e4065a531521ac2", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.667s
user	0m4.230s
sys	0m3.896s
one durable claim, one POST, one issue, zero resend, continuous records

real	3m11.919s
user	1m24.132s
sys	1m17.374s
2026-12-25T09:09:10Z
```

### a-binding.json

```
{"routing":"9a31a256b8a8197f9de866b10c1781682c71d829d8bc180ee5c217c692e98770","repository":"example/aitm-m2-524-fixture","namespace":"42","issue":1,"source":"3334e02b6e336815d26813fb3dd92e9487456e0fe109f5e8d67c60979e797b88","operation":"fe39acb3c51e4647b38d6d853fc94c63","transaction":"cde781fb5e9c48198d550cb3e8b06c73","publication":"0421cc2ba3bb1471681e5b42eb71c39cfdf7166a","policy":"444814de5e2ce76857cb226b36b8f1c7af9d5f1b909e4575d1cb7c048e0eb9b1","workflow":"f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7","state":"backlog","action":"project-backlog"}
```

### a-board.json

```
{"data": {"viewer": {"databaseId": 8}, "node": {"id": "I1", "isArchived": false, "project": {"id": "project", "number": 25, "title": "AITM M2 524 disposable qualification", "public": true, "closed": false}, "content": {"__typename": "Issue", "id": "N1", "number": 1, "repository": {"databaseId": 42, "nameWithOwner": "example/aitm-m2-524-fixture", "visibility": "PUBLIC"}}, "fieldValues": {"nodes": [{"__typename": "ProjectV2ItemFieldTextValue", "field": {"id": "Owner revision-id", "name": "Owner revision"}, "text": "eafa4488d0eed1e0014aa2458002825b2fb7b1787728bfe5b660993d0e169ce3"}, {"__typename": "ProjectV2ItemFieldSingleSelectValue", "field": {"id": "Status-id", "name": "Status"}, "optionId": "backlog", "name": "Backlog"}], "pageInfo": {"hasNextPage": false}, "totalCount": 2}}}}
```

### a-receipt.json

```
{"grant":{"binding":{"routing":"9a31a256b8a8197f9de866b10c1781682c71d829d8bc180ee5c217c692e98770","repository":"example/aitm-m2-524-fixture","namespace":"42","issue":1,"source":"3334e02b6e336815d26813fb3dd92e9487456e0fe109f5e8d67c60979e797b88","operation":"fe39acb3c51e4647b38d6d853fc94c63","transaction":"cde781fb5e9c48198d550cb3e8b06c73","publication":"0421cc2ba3bb1471681e5b42eb71c39cfdf7166a","policy":"444814de5e2ce76857cb226b36b8f1c7af9d5f1b909e4575d1cb7c048e0eb9b1","workflow":"f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7","state":"backlog","action":"project-backlog"},"actor":7,"repository":42,"issue_node":"N1","project":"project","item":"I1","field":"Status-id","option":"backlog","expires":1800000000},"revision":"eafa4488d0eed1e0014aa2458002825b2fb7b1787728bfe5b660993d0e169ce3","request_digest":"64876d676f69f9bbbc1c624ed6694b021a74c0d22c5c7c407aa5345a1473dc69"}
```

### b-1.txt (repeated event lines omitted here only)

```
2026-12-25T09:09:10Z
51fd0cc3377778235f019bd168a7033289de3f75 refs/heads/planning
de361838e013d515e5b03465ed770abb936ccf3c refs/heads/trunk
{"expected_build": "de361838e013d515e5b03465ed770abb936ccf3c", "mismatch": "payload inventory"}
stale exit 1 empty stdout
{"build": "de361838e013d515e5b03465ed770abb936ccf3c", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "e9ea62877f449eb1548f9748678fd59bfb6826581f8510c3ff06c1e9587e3a9c", "location": "e7da74964e74abb4346c430e0459d1af381943c99a1adec06f8b90d79d1d1b38", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d"}}
b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb  1ceffa1bd4215a40455e4c72bb43c75fa1520b32.1
b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb  1ceffa1bd4215a40455e4c72bb43c75fa1520b32.2
d32e9e47ac921ce68dbbd678ed948a741b498993e96a502b85aa6122830338ef  51fd0cc3377778235f019bd168a7033289de3f75.1
d32e9e47ac921ce68dbbd678ed948a741b498993e96a502b85aa6122830338ef  51fd0cc3377778235f019bd168a7033289de3f75.2
aitm_core 291 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
aitm_github 24 54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d
1ceffa1bd4215a40455e4c72bb43c75fa1520b32 824 9801 9798 3 52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd cutover blockers 0, injected unsupported-required-legacy-event
51fd0cc3377778235f019bd168a7033289de3f75 829 9849 9846 3 52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd cutover blockers 0, injected unsupported-required-legacy-event
refs unchanged

real	0m22.993s
user	0m21.213s
sys	0m2.583s
2026-12-25T09:09:33Z
```

### b-2.txt

```
2026-12-25T09:09:33Z
initial records 84f7a83e255c8ad816dc8faaaf8773cd67ee80c3
send
create persisted, dropping reply send 1
send 5 unavailable pending None {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 3}
{"after": "7b554c2663b759def35a1851bf8ece6fa87ad93a", "approved_sha256": "75ae2eb003287ef87d3243cb2872a59ef68514c559d112cd40e4b0b5871e9bc5", "before": "84f7a83e255c8ad816dc8faaaf8773cd67ee80c3", "binding": "3a07abe2999b94c2e33ec5397ba4971888dc11c436d3c5c90c886e0c7e1fd6ef", "code": 5, "counts": {"claims": 1, "issues": 1, "reads": 3, "requests": 1}, "issue": null, "local": "unavailable", "phase": "send", "pid": 12406, "policy": "6f52a1f15fcffb1e6f00240de084cfc35dbf7279d53cee193ec23490e871d024", "publication": "pending"}

real	0m29.357s
user	0m12.627s
sys	0m11.998s
hidden
hidden 5 unavailable pending None {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 4}
{"after": "7b554c2663b759def35a1851bf8ece6fa87ad93a", "approved_sha256": "75ae2eb003287ef87d3243cb2872a59ef68514c559d112cd40e4b0b5871e9bc5", "before": "7b554c2663b759def35a1851bf8ece6fa87ad93a", "binding": "3a07abe2999b94c2e33ec5397ba4971888dc11c436d3c5c90c886e0c7e1fd6ef", "code": 5, "counts": {"claims": 1, "issues": 1, "reads": 4, "requests": 1}, "issue": null, "local": "unavailable", "phase": "hidden", "pid": 14678, "policy": "6f52a1f15fcffb1e6f00240de084cfc35dbf7279d53cee193ec23490e871d024", "publication": "pending"}

real	0m7.112s
user	0m3.222s
sys	0m2.788s
duplicate
duplicate 5 unavailable pending None {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 5}
{"after": "7b554c2663b759def35a1851bf8ece6fa87ad93a", "approved_sha256": "75ae2eb003287ef87d3243cb2872a59ef68514c559d112cd40e4b0b5871e9bc5", "before": "7b554c2663b759def35a1851bf8ece6fa87ad93a", "binding": "3a07abe2999b94c2e33ec5397ba4971888dc11c436d3c5c90c886e0c7e1fd6ef", "code": 5, "counts": {"claims": 1, "issues": 1, "reads": 5, "requests": 1}, "issue": null, "local": "unavailable", "phase": "duplicate", "pid": 15214, "policy": "6f52a1f15fcffb1e6f00240de084cfc35dbf7279d53cee193ec23490e871d024", "publication": "pending"}

real	0m7.463s
user	0m3.296s
sys	0m2.917s
recover
recover 0 completed verified 1 {'claims': 1, 'requests': 1, 'issues': 1, 'reads': 7}
{"after": "0468a388ca03c2b9a1849fc4f8d217475a770106", "approved_sha256": "75ae2eb003287ef87d3243cb2872a59ef68514c559d112cd40e4b0b5871e9bc5", "before": "7b554c2663b759def35a1851bf8ece6fa87ad93a", "binding": "3a07abe2999b94c2e33ec5397ba4971888dc11c436d3c5c90c886e0c7e1fd6ef", "code": 0, "counts": {"claims": 1, "issues": 1, "reads": 7, "requests": 1}, "issue": 1, "local": "completed", "phase": "recover", "pid": 16610, "policy": "6f52a1f15fcffb1e6f00240de084cfc35dbf7279d53cee193ec23490e871d024", "publication": "verified"}
published pending ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c']
reads [('send', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('send', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('send', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('hidden', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 0), ('duplicate', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 2), ('recover', 'repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100', 1), ('recover', 'repos/example/aitm-m2-524-fixture/issues/1', 1)]

real	0m31.377s
user	0m13.386s
sys	0m12.975s
capture verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] []
422052a4c72193f3ab7b9762768b7197a1a89f10f234ab3e11423466c8180777 bc7323c045e248ec2edb3ed421e6d6fa2099658890a1a8dbf32f49af59fca8bd
substituted verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] ['verify', 'verify', 'verify', 'query']
{"phase": "substituted", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.531s
user	0m4.188s
sys	0m3.837s
stale verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] ['verify', 'verify', 'verify', 'query']
{"phase": "stale", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.810s
user	0m4.281s
sys	0m3.979s
missing verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] []
{"phase": "missing", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 0, "signature_checks": 0, "writes": 0, "evidence_unchanged": true}

real	0m9.655s
user	0m4.214s
sys	0m3.914s
incomplete verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] ['verify', 'verify', 'verify', 'query']
{"phase": "incomplete", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.659s
user	0m4.227s
sys	0m3.892s
writer verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] ['verify']
{"phase": "writer", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 0, "signature_checks": 1, "writes": 0, "evidence_unchanged": true}

real	0m9.421s
user	0m4.161s
sys	0m3.803s
self verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] ['verify', 'verify', 'verify', 'query']
{"phase": "self", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.580s
user	0m4.199s
sys	0m3.835s
digest verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] []
{"phase": "digest", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 0, "signature_checks": 0, "writes": 0, "evidence_unchanged": true}

real	0m9.255s
user	0m4.115s
sys	0m3.699s
accepted verified [] ['verify', 'verify', 'verify', 'query', 'verify']
{"phase": "accepted", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": false, "exact_pending_checked": true, "queries": 1, "signature_checks": 4, "writes": 0, "evidence_unchanged": true}
signed evidence hashes {"allowed": "823bf9e98d260c5d69a63976c7c4617df6c75a6bff1a1c4b3c6667ce2dc2b1b1", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "board": "9583d6af0d05bbad65b49e28b207e097fc8ec430366ebb4a7deb8fdfa8c74df8", "issuer.sig": "83b4c4e2c870f260ffbc03186865c41bf57dc878077e6ea20b335cec1e1d80f6", "receipt": "5aa448e53604af093b7e9d4fc4a9bc801136eb9c09be72be1870b14d7fa7d5bf", "server.db": "0ce0f8772e06d81eb1e0e4a6adb97d8bf545ed158fa474f71ff411aeea7857fe", "writer.sig": "1df4bdcb6bd1c3b0d7bc8a5a31e44bb35b4904e81fa4b50c7d26c20a745d14b0", "wrong": "f489d12f4bdad916f4038ee3aafdb56dde194770291af075c2cbe22c3e24192e", "wrong.sig": "037b6838e172216a086c5f2142728db03d70727c9360ccef68e9972a90ed9e70"}

real	0m11.640s
user	0m5.070s
sys	0m4.725s
recheck verified ['project-backlog:f1515c2c231d4b44a3b84fb2fcca316c'] ['verify', 'verify', 'verify', 'query']
{"phase": "recheck", "publication": "verified", "tip": "0468a388ca03c2b9a1849fc4f8d217475a770106", "binding": "f7bf5f236e357d738dd71aaa31b20cb45689e5a6e0b48554727637649b3c2751", "pending": true, "exact_pending_checked": true, "queries": 1, "signature_checks": 3, "writes": 0, "evidence_unchanged": true}

real	0m9.492s
user	0m4.188s
sys	0m3.836s
one durable claim, one POST, one issue, zero resend, continuous records

real	3m10.629s
user	1m23.298s
sys	1m16.984s
2026-12-25T09:12:43Z
```

### b-binding.json

```
{"routing":"064ec1a3897a9a6721fc1b4232f693476e746283cdad87b15071baf15d4d833e","repository":"example/aitm-m2-524-fixture","namespace":"42","issue":1,"source":"b74434bc42d87cbd713c1ae67810e215af82c0541b802fcbf45b45ae13acbe0d","operation":"f1515c2c231d4b44a3b84fb2fcca316c","transaction":"72d79efbad264fb9991704d8ea4f4914","publication":"0468a388ca03c2b9a1849fc4f8d217475a770106","policy":"6f52a1f15fcffb1e6f00240de084cfc35dbf7279d53cee193ec23490e871d024","workflow":"f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7","state":"backlog","action":"project-backlog"}
```

### b-board.json

```
{"data": {"viewer": {"databaseId": 8}, "node": {"id": "I1", "isArchived": false, "project": {"id": "project", "number": 25, "title": "AITM M2 524 disposable qualification", "public": true, "closed": false}, "content": {"__typename": "Issue", "id": "N1", "number": 1, "repository": {"databaseId": 42, "nameWithOwner": "example/aitm-m2-524-fixture", "visibility": "PUBLIC"}}, "fieldValues": {"nodes": [{"__typename": "ProjectV2ItemFieldTextValue", "field": {"id": "Owner revision-id", "name": "Owner revision"}, "text": "422052a4c72193f3ab7b9762768b7197a1a89f10f234ab3e11423466c8180777"}, {"__typename": "ProjectV2ItemFieldSingleSelectValue", "field": {"id": "Status-id", "name": "Status"}, "optionId": "backlog", "name": "Backlog"}], "pageInfo": {"hasNextPage": false}, "totalCount": 2}}}}
```

### b-receipt.json

```
{"grant":{"binding":{"routing":"064ec1a3897a9a6721fc1b4232f693476e746283cdad87b15071baf15d4d833e","repository":"example/aitm-m2-524-fixture","namespace":"42","issue":1,"source":"b74434bc42d87cbd713c1ae67810e215af82c0541b802fcbf45b45ae13acbe0d","operation":"f1515c2c231d4b44a3b84fb2fcca316c","transaction":"72d79efbad264fb9991704d8ea4f4914","publication":"0468a388ca03c2b9a1849fc4f8d217475a770106","policy":"6f52a1f15fcffb1e6f00240de084cfc35dbf7279d53cee193ec23490e871d024","workflow":"f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7","state":"backlog","action":"project-backlog"},"actor":7,"repository":42,"issue_node":"N1","project":"project","item":"I1","field":"Status-id","option":"backlog","expires":1800000000},"revision":"422052a4c72193f3ab7b9762768b7197a1a89f10f234ab3e11423466c8180777","request_digest":"bc7323c045e248ec2edb3ed421e6d6fa2099658890a1a8dbf32f49af59fca8bd"}
```

### compare.py

```
import sys,json,hashlib
from pathlib import Path
prefix=sys.argv[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):
 return [json.loads(l) for l in p.read_text().splitlines() if l.startswith('{')]
def census(p):
 return p.read_text().split('\n',1)[1].split('\nreal')[0]
seen=set()
for trial in 'ab':
 root=Path(prefix+'-'+trial+'-2')/'fixture'
 assert census(Path(prefix+'-'+trial+'-1.log'))==census(Path('s1-a-1.log'))
 log=Path(prefix+'-'+trial+'-2.log')
 values=rows(log)
 assert [v['phase'] for v in values]=='send hidden duplicate recover substituted stale missing incomplete writer self digest accepted recheck'.split()
 send,hidden,duplicate,recover=values[:4]
 assert len({v['pid'] for v in values[:4]})==4
 assert all([v['counts'][k] for k in ('claims','requests','issues')]==[1,1,1] for v in values[:4])
 assert all(v['binding']==send['binding'] for v in values[:4])
 receipt=json.loads((root/'receipt').read_bytes())
 b=receipt['grant']['binding']
 assert b==json.loads((root/'binding').read_bytes())
 assert b['publication']==recover['after'] and b['issue']==1 and b['operation'] not in seen
 assert b['operation'] in log.read_text()
 seen.add(b['operation'])
 reader=values[4:]
 assert all(v['tip']==b['publication'] and v['binding']==sha((root/'binding').read_bytes()) and v['pending']==(v['phase']!='accepted') and v['writes']==0 and v['evidence_unchanged'] for v in reader)
 assert sum(v['queries'] for v in reader)==6
 print(trial,'M1 equal, M2 one POST, six queries, one current acceptance, no reader writes')
 for f in ('binding','receipt','board'):
  (Path('lab')/('m'+prefix[1])/f'{trial}-{f}.json').write_bytes((root/f).read_bytes())
```

### comparison.txt

```
a M1 equal, M2 one POST, six queries, one current acceptance, no reader writes
b M1 equal, M2 one POST, six queries, one current acceptance, no reader writes
```

### phase.py

```
import os,sys,json,subprocess,sqlite3
from pathlib import Path
from aitm_core.cli import stories
from aitm_github import issuance
from aitm_github.host import Host
from aitm_core.models.config import DeliveryTarget
for mod in (stories,issuance):
 assert Path(mod.__file__).resolve().is_relative_to(Path(sys.prefix))
sys.path.append(sys.argv[1])
from test_host import Exchange,scope
from test_backlog import issue
folder=Path(sys.argv[2])
phase=sys.argv[3]
os.chdir(folder/'root')
for name in ('fixture-planning','fixture-remote'):
 assert subprocess.check_output(['git','remote','get-url',name],text=True).strip()==str(folder/name)
def plan(*args):
 return subprocess.check_output(['git','-C',folder/'fixture-planning',*args],text=True).strip()
def records():
 return plan('ls-tree','-r','--name-only','records').splitlines()
def single(suffix):
 path,=[p for p in records() if p.endswith(suffix)]
 return json.loads(plan('show','records:'+path))
db=sqlite3.connect(folder/'server.db')
db.execute("pragma synchronous=FULL")
db.executescript('''
CREATE TABLE IF NOT EXISTS claims(key TEXT PRIMARY KEY, request TEXT);
CREATE TABLE IF NOT EXISTS requests(pid INTEGER,phase TEXT,path TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS issues(number INTEGER PRIMARY KEY, row TEXT);
CREATE TABLE IF NOT EXISTS reads(pid INTEGER,phase TEXT,path TEXT,visible INTEGER);
''')
def claim(key,request):
 assert single('/claim-1.json')['key']==key.split(':')[1]
 with db:
  return db.execute('insert or ignore into claims values(?,?)',(key,request)).rowcount==1
def server(method,path,data):
 root='repos/'+scope().repository+'/issues'
 if method=='POST':
  assert db.execute("select count(*) from claims").fetchone()==(1,) and not db.in_transaction
  assert path==root
  with db: db.execute('insert into requests values(?,?,?,?)',(os.getpid(),phase,path,json.dumps(data)))
  with db:
   n=db.execute('select count(*) from issues').fetchone()[0]+1
   db.execute('insert into issues values(?,?)',(n,json.dumps(issue(n)|data)))
  print('create persisted, dropping reply',phase,n,flush=True,file=sys.stderr)
  if phase=='crash':os._exit(75)
  raise TimeoutError('lost response')
 assert method=='GET'
 rows=[json.loads(r) for r, in db.execute('select row from issues')]
 if phase=='hidden': rows=[]
 if phase=="duplicate":rows=rows+rows
 if phase=="unrelated":rows=[issue(5)]
 with db: db.execute('insert into reads values(?,?,?,?)',(os.getpid(),phase,path,len(rows)))
 if path==root+'?state=all&per_page=100':return rows
 assert path==root+'/1'
 return rows[0]
ex=Exchange()
ex.handler=server
from aitm_core.cli.app import main
from aitm_core.providers.backlog import GraduationIntent
import contextlib,io
approved=GraduationIntent.model_validate_json((folder/'approved.json').read_bytes())
from aitm_github import pilot_draft
from aitm_core.providers.identity import DispatchClaim, ReservationRecord
from hashlib import sha256
assert Path(pilot_draft.__file__).resolve().is_relative_to(Path(sys.prefix))
ex.repo.update(private=False,visibility="public")
ex.project.update(public=phase!="visibility")
def policy():
 return sha256(b"aitm.policy-selection/v1\0aitm.user.toml\0"+Path("aitm.user.toml").read_bytes()).hexdigest()
def lookup(k):
 row=db.execute("select request from claims where key=?",(k,)).fetchone()
 return row[0] if row else None
def published(g,r,c):
 return g==grant and ReservationRecord.model_validate(single('/reservation.json')).reservation==r and DispatchClaim.model_validate(single('/claim-1.json'))==c
if phase=='foreign':
 approved=approved.model_copy(update={'delivery_target':approved.delivery_target.model_copy(update={'repository':'example/aitm-m2-524-foreign'})})
pin=sha256(b"aitm.policy-selection/v1\0aitm.user.toml\0"+subprocess.check_output(["git","show","HEAD:aitm.user.toml"])).hexdigest()
grant=pilot_draft.PilotGrant(scope(),approved,pin,1800000000)
p=pilot_draft.PilotDraftIssuer(grant,ex,claim,lookup,lambda:1800000000 if phase=='expired' else 1799999999,policy,published)
negative=phase in ('expired','foreign','unrelated','visibility')
before=plan('rev-parse','records')
if phase=='send' or negative:
 args=['--draft',(folder/'draft').read_text(),'--kind','epic','--target','refs/heads/trunk']
else:
 args=['resume',single('/reservation.json')['reservation']['intent']['operation_id']]
sys.argv=['aitm','--json','graduate',*args]
out=io.StringIO()
with contextlib.redirect_stdout(out):
 code=main(draft_issuer=p)
r=json.loads(out.getvalue())
after=plan('rev-parse','records')
counts={k:db.execute('select count(*) from '+k).fetchone()[0] for k in ('claims','requests','issues','reads')}
receipt=dict(phase=phase,pid=os.getpid(),policy=pin,approved_sha256=sha256((folder/'approved.json').read_bytes()).hexdigest(),before=before,after=after,code=code,counts=counts,local=r['local'],publication=r['publication'],issue=r.get('issue'),binding=lookup('draft:'+approved.source.semantic_key))
print(phase,code,r['local'],r['publication'],r.get('issue'),counts,flush=True)
(folder/(phase+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
assert all(counts[k]==int(not negative) for k in ('claims','requests','issues'))
if phase=='recover':
 assert r['issue']==1 and r['local']=='completed' and r['publication']=='verified'
 assert single('/issue.json')['result']['issue']['number']==1
else:
 assert code!=0 and not r.get('issue')
 assert not any(x.endswith(('/issue.json','/owner.json','/graduated.json')) or x.startswith('.aitm/stories/') for x in records())
 if not negative:assert r['local']=='unavailable' and r['publication']=='pending'
 if phase in ('hidden','duplicate'):assert before==after
print(json.dumps(receipt,sort_keys=True))
if phase=='send':assert code==5
if phase=='recover':
 assert code==0 and before!=after
 assert r['pending']==['project-backlog:'+single('/reservation.json')['reservation']['intent']['operation_id']]
 print('published pending',r['pending'])
 assert db.execute('select phase from requests').fetchall()==[('send',)]
 reads=db.execute('select phase,path,visible from reads').fetchall()
 assert [p.split('/')[-1] for step,p,n in reads if step=='recover' and n==1][-2:]==['issues?state=all&per_page=100','1']
 print('reads',reads)
```

### replay.py

```
import os,sys,json,subprocess,sqlite3
from pathlib import Path
from aitm_core.cli import stories
from aitm_github import issuance
from aitm_github.host import Host
from aitm_core.models.config import DeliveryTarget
for mod in (stories,issuance):
 assert Path(mod.__file__).resolve().is_relative_to(Path(sys.prefix))
sys.path.append(sys.argv[1])
from test_host import Exchange,scope
from test_backlog import issue
folder=Path(sys.argv[2])
phase=sys.argv[3]
os.chdir(folder/'root')
for name in ('fixture-planning','fixture-remote'):
 assert subprocess.check_output(['git','remote','get-url',name],text=True).strip()==str(folder/name)
def plan(*args):
 return subprocess.check_output(['git','-C',folder/'fixture-planning',*args],text=True).strip()
def records():
 return plan('ls-tree','-r','--name-only','records').splitlines()
def single(suffix):
 path,=[p for p in records() if p.endswith(suffix)]
 return json.loads(plan('show','records:'+path))
import io,contextlib,hashlib
from aitm_core.cli.app import main
from aitm_core.providers.backlog import GraduationIntent
from aitm_core.providers.projection_recovery import Binding,Grant
from aitm_github import projection_reader as pr
assert Path(pr.__file__).resolve().is_relative_to(Path(sys.prefix))
before=plan("rev-parse","records")
op=single("/reservation.json")["reservation"]["intent"]["operation_id"]
approved=GraduationIntent.model_validate_json((folder/"approved.json").read_bytes())
calls=[]
def denied(*args):
 calls.append("forbidden")
 raise AssertionError
issuer=issuance.DraftIssuer(Host(scope(),denied,denied),approved,lambda:True)
captured=[]
class Capture:
 def resolve(self,b):
  captured.append(b)
  return None
def invoke(reader):
 sys.argv=["aitm","--json","graduate","resume",op]
 out=io.StringIO()
 with contextlib.redirect_stdout(out):
  code=main(draft_issuer=issuer,projection_reader=reader)
 r=json.loads(out.getvalue())
 assert code==0 and r['issue']==1 and r['publication']=='verified' and r['operation_id']==op,r
 assert before==plan("rev-parse","records")
 assert 'forbidden' not in calls
 assert r['pending']==([] if phase=='accepted' else ['project-backlog:'+op]),r
 print(phase,r['publication'],r['pending'],calls,flush=True)
 return r
if phase=='capture':
 invoke(Capture())
 b,=captured
 assert b.publication==before and b.issue==1 and b.operation==op and b.state=='backlog'
 assert b.namespace==str(scope().repository_id) and b.repository==scope().repository
 (folder/'binding').write_text(b.model_dump_json())
 sys.exit()
b=Binding.model_validate_json((folder/'binding').read_bytes())
grant=Grant(binding=b,actor=7,repository=42,issue_node="N1",project="project",item="I1",field="Status-id",option="backlog",expires=1800000000)
assert b.namespace==str(grant.repository)==str(scope().repository_id) and b==grant.binding and before==b.publication
def hashed(data):return hashlib.sha256(data).hexdigest()
def stamp():
 return {k:hashed((folder/k).read_bytes()) for k in ('board','receipt','issuer.sig','writer.sig','wrong','wrong.sig','allowed','server.db','binding')}
if phase=='seed':
 from test_projection_reader import fixture
 ack,board=fixture(grant)
 assert board['data']['node']['content']['repository']['visibility']=='PUBLIC'
 (folder/'board').write_text(json.dumps(board))
 for name,body in [('receipt',ack.model_dump_json().encode()),('wrong',ack.model_copy(update={'request_digest':'0'*64}).model_dump_json().encode())]:
  (folder/name).write_bytes(body)
  for actor in (['issuer','writer'] if name=='receipt' else ['issuer']):
   sig=subprocess.check_output(['ssh-keygen','-Y','sign','-n','aitm-1448','-f',folder/actor],input=body)
   (folder/((actor if name=='receipt' else name)+'.sig')).write_bytes(sig)
 print(ack.revision,ack.request_digest)
 sys.exit()
initial=stamp()
def records_for(g):
 assert g==grant
 if phase=='missing':return []
 name='wrong' if phase=='digest' else 'receipt'
 sig={'digest':'wrong','writer':'writer'}.get(phase,'issuer')
 return [((folder/name).read_bytes(),(folder/(sig+'.sig')).read_bytes())]
def authenticate(body,sig):
 signature=folder/({'digest':'wrong','writer':'writer'}.get(phase,'issuer')+'.sig')
 calls.append('verify')
 return sig==signature.read_bytes() and subprocess.run(['ssh-keygen','-Y','verify','-n','aitm-1448','-I','issuer','-f',folder/'allowed','-s',signature],input=body,capture_output=True).returncode==0
def read(query,variables):
 if not (query==pr.QUERY and variables=={'id':'I1'} and query.startswith('query ') and 'mutation' not in query):denied()
 calls.append('query')
 response=json.loads((folder/'board').read_bytes())
 node=response['data']['node']
 if phase=='substituted':node['id']='I2'
 if phase in ('stale','recheck'):node['fieldValues']['nodes'][0]['text']='old'
 if phase=='incomplete':node['fieldValues']['pageInfo']['hasNextPage']=True
 if phase=='self':response['data']['viewer']['databaseId']=grant.actor
 return response
reader=pr.BacklogReader(scope(),grant,8,lambda g:g==grant and plan('rev-parse','records')==g.binding.publication,records_for,authenticate,read)
r=invoke(reader)
assert initial==stamp()
assert calls.count('query')==int(phase not in ('writer','missing','digest'))
if phase=='writer':assert 'verify' in calls
print(json.dumps(dict(phase=phase,publication=r['publication'],tip=before,binding=initial['binding'],pending=bool(r['pending']),exact_pending_checked=True,queries=calls.count('query'),signature_checks=calls.count('verify'),writes=calls.count('forbidden'),evidence_unchanged=True)))
assert r['publication']=='verified' and b.publication==before and b.operation==op
print('signed evidence hashes',json.dumps(initial,sort_keys=True)) if phase=='accepted' else None
```

### run.sh

```
set -eu
umask 077
A=$D/lab/m2
V=$D/install
mkdir "$X" "$X/home" "$X/tmp" "$X/private"
cd "$X"
safe(){ env -i PATH="$V/bin:/usr/bin:/bin" HOME="$X/home" TMPDIR="$X/tmp" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file GIT_NO_LAZY_FETCH=1 GIT_TERMINAL_PROMPT=0 sandbox-exec -p "(version 1)(allow default)(deny network*)$extra" "$@"; }
extra=''
iso(){ safe "$V/bin/python" -IB "$@"; }
G=$D/src/packages/aitm-github/tests
J=$X/fixture
iso "$A/setup.py" "$D/src/packages/aitm-core" "$J" > setup.log
echo "initial records $(safe git -C "$J/fixture-planning" rev-parse records)"
for phase in send hidden duplicate recover; do
 echo "$phase"
 time iso "$A/phase.py" "$G" "$J" "$phase"
done
iso "$A/replay.py" "$G" "$J" capture
for who in issuer writer; do
 safe ssh-keygen -q -t ed25519 -N '' -C offline -f "$J/$who"
done
echo "issuer $(cat "$J/issuer.pub")" > "$J/allowed"
iso "$A/replay.py" "$G" "$J" seed 2>sign.log
mv "$J"/{issuer,writer} "$X/private/"
chmod 400 "$J"/{board,receipt,issuer.sig,writer.sig,wrong,wrong.sig,allowed,server.db,binding}
extra="(deny file-read* (subpath \"$X/private\"))(deny file-write* (subpath \"$J/fixture-planning\") (literal \"$J/server.db\"))"
for phase in substituted stale missing incomplete writer self digest accepted recheck; do
 time iso "$A/replay.py" "$G" "$J" "$phase"
done
iso - "$J" <<'PY'
import sqlite3,sys,json
from pathlib import Path
j=Path(sys.argv[1])
db=sqlite3.connect((j/'server.db').as_uri()+'?mode=ro&immutable=1',uri=True)
assert [db.execute('select count(*) from '+t).fetchone()[0] for t in ('claims','requests','issues')]==[1,1,1]
s,h,d,r=[json.loads((j/(p+'.json')).read_bytes()) for p in ('send','hidden','duplicate','recover')]
assert s['after']==h['before']==h['after']==d['before']==d['after']==r['before']
for key in ('policy','approved_sha256','binding'):
 assert len({x[key] for x in (s,h,d,r)})==1 and r[key]
assert json.loads((j/'binding').read_bytes())['publication']==r['after']
print('one durable claim, one POST, one issue, zero resend, continuous records')
PY
```
