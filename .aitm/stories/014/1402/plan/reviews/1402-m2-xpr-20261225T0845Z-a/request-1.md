Formal direct XPR kburson/aitm #1402 m2 round 1. Independent Grok 4.7 High reviewer, Codex author/responder. No tools or delegation. Assess exact m2 SHA256 0057439c8e5eaf2c72c5c3f7fbdf9a7b300377c16937344ee60e1ba06bc4c90c below for material correctness, evidence and scope. Decide independently. Return ACCEPT or REVISE naming kind and exact digest, open finding IDs with reasons or explicitly none, under 400 words. Require all material findings closed. Document reviews precede implementation. Evidence reviews assess whether reported outcomes including any hold are justified.
TARGET START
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
TARGET END
Owner authorizes only disconnected M1–3 reruns, planning evidence, ordinary Git readback and direct formal XPR as in #1449, superseding broker requirement. No live operations, credentials, new stories, product changes or PR. Planning base 51fd0cc3377778235f019bd168a7033289de3f75.
# #1402 · Recovery in small, independently verified steps

25 December 2026 UTC · Owner approved five P0 defect records only. [Product theme and lessons](../../../000/1/design/2026-12-25-composable-sdlc.md) · [Acceptance contract](../design/adoption.md) · [Previous checkpoint](2026-12-24-1402-resumption.md)

## Delivery outcome

Use a pinned AITM installation to complete one native parent and child with verified effects, recovery and signed evidence on the real repository. Leave #1260 blocked until the evidence is independently accepted. The original nine completed children stand. Keep the parent in Dev for coordination. No unapproved expansion or automated PR work.

The owner selected a public disposable repository and public Project for the pilot. This supersedes the older private **test target** assumption only. Keep the private adapter's default refusal intact. Use synthetic data, never real payloads or credentials in a public fixture. No change to actual Project 24 visibility. The prior pilot is retired. No previous operational grant is reusable.

## Five P0 defects

| Rank | Defect | Estimate |
|---:|---|---:|
| 100 | [#1445](https://github.com/kburson/aitm/issues/1445) Import the ten blocked legacy story updates without losing evidence | 3 h |
| 110 | [#1446](https://github.com/kburson/aitm/issues/1446) Detect a mismatched installed launcher before starting native work | 2 h |
| 120 | [#1447](https://github.com/kburson/aitm/issues/1447) Issue one public pilot parent through the installed draft issuer | 4 h |
| 130 | [#1448](https://github.com/kburson/aitm/issues/1448) Verify Backlog acknowledgement through a separate Project reader | 3 h |
| 140 | [#1449](https://github.com/kburson/aitm/issues/1449) Recover one interrupted Project field repair without a duplicate write | 4 h |

These are standalone root-level defects. All five block #1402. Clear and verify all five before resuming native adoption work. Ranks indicate their planned order. Estimates are preliminary agent-hours including review effort, excluding external waits. The ceiling is four agent-hours per defect. Stop sooner if the proof needs a wider change. Record the first failing input, expected and actual results, retained evidence and proposed decision. Do not start another investigation, issue or implementation on that basis.

## Milestones and cadence

Proposed cadence from the first authorized pickup: run a cumulative integration demonstration after every two accepted defects or five working days, whichever comes first, and at each row below. Use a five-working-day checkpoint even when blocked. The target is a verified increment or an explicit failed proof. Neither the clock nor closing issues grants release credit. Each future epic should fit one usable demonstration with a stable input, an observable output and an independent replay. Keep #1402 as the existing acceptance umbrella.

| Milestone | Demonstration and exit evidence |
|---|---|
| 1 · Inspect real history from the intended installation | Select the pinned build, reject the stale build, and dry-run the historical input. Compare with the baseline below, then scan current planning. Retain both results |
| 2 · Recover issuance and acknowledge Backlog | Through the selected installation, compose the public fixture issuer and separate reader. Lose the response, restart and verify one logical issue and one current acknowledgement. Show stale evidence holds. If the two isolated proofs cannot connect, this milestone fails |
| 3 · Repair without duplicating | Add a deliberately wrong Status, recover a lost reply and verify current state independently. Rerun milestones 1 and 2. Repeat with an already correct field and no send |
| 4 · Hosted integration | Fresh approval for resources, actors, expiry, cost, backup, restore and retirement before provisioning. Run installed parent and plan-entry child against a public disposable pair. Verify pending recovery, parent Dev first, missing and stale guard refusals, authorized manual PR, exact CI, blocker accuracy, 14 ordered results per subject, terminal checks, independent signatures and cleanup |
| 5 · Rehearsal and real adoption | Rehearse migration on disconnected copies. Verify deterministic prediction, reservation safety, interruption and byte-equivalent recovery. Only under a separate signed grant freeze and recheck inputs, publish at the expected tip and verify history. Separately qualify a real non-bootstrap parent and leaf with independent readback and all acceptance checks |

For each demonstration publish the pinned build and inputs, prior state, expected and observed result, effect count, time, recovery trace, reviewer verdict and remaining gaps. Repeat earlier proofs with the current candidate. On regression stop progression, retain the last good evidence and classify the failing boundary. No fabricated receipts. Milestones 4 and 5 remain acceptance obligations, not new stories. Five closed defects cannot establish full adoption.

## Baseline and risk

The reviewed installed CLI at trunk 4637c7bc4 produced identical disconnected dry-run reports twice against [planning 1ceffa1bd](https://github.com/kburson/aitm/tree/1ceffa1bd4215a40455e4c72bb43c75fa1520b32). SHA-256 e1cd9037ff8bfcc7fe18cee6fccb0741fd5eb3018f8e78dae1286b56e0364f5c. Of 9,801 events across 824 stories, 9,788 mapped. Ten mandatory core.story.updated records block cutover. They are #1238 line 3, #1402 line 16, #1438 and #1439 line 3, #1440 lines 3 and 11, and #1441 and #1442 lines 3 and 8. The cleanup agent authored the six rank and estimate updates. The other three opaque records belong to #1158. Preserve the 52 unresolved issuance reservations. No declaration alone clears the mandatory blockers.

The default command pointed to build 0edce47af26f. Same package version labels hid the missing injection interfaces. Existing Core supports scoped issuers and a projection reader. Authenticated session binding is separate. The disposable adapter rejects public resources. Bot REST metadata and owner admin access do not establish independent readback or a scoped writer. The #1437 replay had synthetic keys and matching values. #1442 used manual bootstrap. Neither established a native hosted cycle.

## Review and publication rules

Each story requires separate Grok XPR acceptance for its exact design and implementation plan before implementation. Require Grok XPR on every PR head before merge, rechecking drift, CI and independent gates. Preserve the [peer-review improvement designs](../../../000/1/design/2026-12-25-peer-review.md). Primary authority and broker status were unavailable at intake. Direct consultations are advisory only. No story design, implementation plan, code change, operational window, automatic PR or cutover has been accepted here.

Grok 4.7 High and Claude Opus 5.5 High independently advised on the five intake boundaries. Their feedback informed the pinned dry-run counts, isolation limits, per-defect budgets and cumulative checks. Advisory packet SHA-256 544b39a2d2459d671a2cac6b117edeb9556af144e8823e233146aff2d24a6e19. These consultations confer no XPR credit.
# #1402 cumulative disconnected qualification

Codex owns this bounded assessment. Owner authorization covers only recovery milestones 1 through 3, planning evidence and formal direct XPR. Keep #1402 Dev and #1260 blocked. No product edits, new work items, PRs, hosted pilot access, real authority, migration apply or operational changes. No adoption or delivery inference. Allow ordinary Git evidence exchange outside the isolated lab.

Freeze landed #1450–1454 at de361838e013d515e5b03465ed770abb936ccf3c and refreshed planning at 51fd0cc3377778235f019bd168a7033289de3f75 before adding evidence. Use a single verified private noneditable installation. Fail closed on payload, launcher, callable or pin mismatch. Network-denied processes use isolated homes, file Git and fresh synthetic authority only. Old proof supplies expectations and methods, never results. Preserve original history, keys and worktrees untouched.

1. Reject existing stale launcher before dispatch. Inspect both the historical recovery input and frozen current planning twice via installed dry run. Expect exactly ten newly understood updates versus historical baseline, only three opaque #1158 records, all 52 unresolved reservations still protected and no mandatory blocker. An injected unknown required event must block. Zero publication.
2. On one continuous synthetic public disposable parent fixture, bind one operation to one durable claim. Drop the create response after persistence. Fresh processes hold ambiguous or absent observations and reconcile the exact issue without resending. Pass the actual published binding through installed resume to a distinct signed evidence reader. Missing, forged and stale evidence must leave the original action pending. Only a current authenticated match with independent viewer clears it. Recheck stale after success. Preserve records and count effects.
3. Independently use disconnected original #1437 child publication copies, never a reconstructed substitute. Persist one simulated wrong-to-correct Status SET after durable claim and die before reply. Restart by observation, verify unchanged identity and Owner, publish local proof by expected tip and observe again. Replay must never resend. Already correct on another copy must consume and send nothing. Single-writer cooperation and authoritative synthetic reads are assumptions.

Every stage repeats all earlier gates on fresh inputs, including a second isolated replay. Compare semantic outcomes despite fresh keys, paths and Git IDs. Stop progression at first regression, retain failing input, expected versus actual effects, time, prior success and proposed decision. Distinguish harness failure from product failure. Require fresh independent direct Grok 4.7 High acceptance for design and plan before implementation and each exact evidence packet before advancement. No credit on drift. Preserve unanswered gates, especially hosted integration and real adoption.

## Separate history oracles

Historical 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 alone must move from 9,788 mapped of 9,801 to 9,798. Require exactly the ten core.story.updated identities at #1238:3, #1402:16, #1438:3, #1439:3, #1440:3,11, #1441:3,8 and #1442:3,8. Compare the entire historical ordered mapping against the hash-pinned pre-fix model after moving just these ten from opaque and removing only their ten cutover blockers. For each verify original path, line, raw digest, complete preserved event including provenance and data against the original evidence. The three #1158 opaque records are additional and remain unchanged.

For refreshed planning independently enumerate all records by path, line and raw digest. Require unchanged historical records and evidence including the ten above, same three opaque identities and same reservation set. Inventory every addition with its own source identity, type and disposition. Require each mapped once with no missing, extra, conflicting or blocked additions. Derive totals from this inventory, never apply the historical count delta to later events. Stop on unexplained differences.
# #1402 execution plan and preflight

Budget up to four active agent-hours for this local assessment. Start 2026-12-25 08:45 UTC. Pinned trunk de361838e013d515e5b03465ed770abb936ccf3c includes the five consecutive squash deliveries #1450 through #1454. Planning 51fd0cc3377778235f019bd168a7033289de3f75 records #1445–49 done and #1260 blocked by #1402. Recheck trunk before each stage. Freeze this pre-evidence planning snapshot for all stages. Verify subsequent planning movement is only our scoped evidence or stop and assess. No lifecycle changes.

1. After both document XPRs, create fresh private directories. Use Git archive of pinned trunk, offline uv builds of Core and GitHub, CPython 3.13.9 isolated copy install including test dependencies. Require exact #1449 wheel SHA256 values 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 and 54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d respectively. Compare package files to source. Keep bootstrap interpreter, OS and cached dependencies trusted. Adapt only BUILD and GitHub wheel constant of private #1446 qualification script to those independent pins. Preserve checks including interpreter, shebang, script, payload, ports and historical result. No product change or stock current-build support claim.
2. Run lab processes via sandbox-exec denying network, empty environment with private HOME/TMPDIR, isolated Python, file-only Git, disabled prompts and ambient Git config. No inherited credentials. Use independent local Git objects without remotes for scans. For each stage run two fresh trials of every applicable proof, independent directories and processes, same selected installation. Recheck pins and compare results, including normalized effect counts. Capture UTC and elapsed times, exit codes, reports or their digests, claims, readbacks and recovery timings. Record harness errors separately and retry only confirmed setup errors on clean copies.
3. M1 use trusted bootstrap with writes denied except null. Require stale 0edce47af26f payload refusal with empty stdout, selected receipt matches historical digest b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb. Run installed JSON migrate v0 --dry-run twice per tip including 1ceffa1bd4215a40455e4c72bb43c75fa1520b32. Compare byte equality, historical 824/9801/9798 against 9788 mapped, inspect ten exact origins and source digests, three #1158 opaque, no cutover blockers. Check complete reserved origin/key fingerprint from #1445 and all 52 entry_reserved predicates plus free control. Inject unknown required shape into in-memory inventory copy and require cutover refusal. Compare Git refs pre/post.
4. M2 adapt #1447 setup and phases, then #1448 capture, seed and reader against that same root, SQLite and records ref. No reset. Use fresh draft intent and grant. Require one FULL committed unique claim and POST, issue 1 stored before timeout, pending, hidden and duplicate holds with no tip movement, exact list/detail recovery and verified publication on restart. Bind actual reservation operation, repo, issue and publication to installed resume. Generate fresh issuer and writer Ed25519 test keys per trial. Trust only issuer for signed receipt. Reject wrong item, stale Owner, missing, incomplete, writer, self and wrong digest. Require current viewer 8 clears exact action and stale restores pending, immutable evidence and unchanged tip, no writer access on reads. Test helpers supply fakes only.
5. M3 verify #1437 bundle against ledger, tip 5304e95b51a161a103947ea1e9456f2754accb1c and ancestor 3e507f8bf7538b3b36c03f04513341c77f543fb7. Copy original binding and board only, check child event hash. Adapt #1449 phases with fresh synthetic scope, writer 7 and viewer 8. Check correct control, drift, ambiguity, missing authority and competitor. Require one durable consume, Dev to Backlog SET, exit 75 before reply, fresh independent observation with changed timestamp, stable Owner, local CAS proof-only commit, post-publication read and unchanged repeat. Verify totals from store.
6. Publish sanitized drivers, inputs, results, limitations and review collateral under #1402 only. Each stage packet includes or binds exact replay material by digest with substantive content for review. Check all SHA256s, direct reviewer identity and findings, portable replay, scoped Git push and remote readback. Checkpoint each round. Code and live gates remain separate. Stop and submit a bounded failure record on genuine regression, retain prior evidence and propose a decision without fixing product or proceeding. No credentials, original fixture data or private transport identifiers published.

## Mandatory execution matrix and distinct baselines

Run M1 twice independently at stage 1. At stage 2 run M1 and M2 in each of two fresh trials. At stage 3 run M1, M2 and M3 in each of two fresh trials. No cached prior-stage result counts. In EACH M3 trial use a separate second copy initialized at correct Backlog, require zero claims consumed AND zero SETs, independently verify current state. This is separate from the repaired copy replay whose cumulative counts must remain one each.

Each M1 trial makes two installed CLI scans of 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 and two of 51fd0cc3377778235f019bd168a7033289de3f75. The importer changed on trunk. The historical data did not change. The older importer on the historical data mapped 9788. The selected build must map 9798 on that SAME historical input. Compare to the #1445 historical pre-fix ordered model SHA256 e044b84b7c252ab07e8f7b0fc112b0065952922a2274d783819cc01b3234ec66 as specified by Separate history oracles in the design. Verify every retained identity and independently enumerate every refreshed addition against Git and its mapping, including raw digests, dispositions and counts. Expect only the same three opaque and 52 reservations. Do not impose historical totals on refreshed data.

The accepted design phrase “consume and send nothing” means consume nothing AND send nothing. Zero consumption is mandatory for the already-correct copy. Reject a count of one on that copy even if the writer never sends. Count durable claim consumption separately from publication of local verification evidence.
