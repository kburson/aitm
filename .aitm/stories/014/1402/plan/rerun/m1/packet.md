# #1402 M1 · Installed history inspection

Both fresh disconnected trials passed on de361838e013d515e5b03465ed770abb936ccf3c (tree d6e795705aeca07f2cc73bc2338376b32dabf055). Stock qualification pins d948ddf54 and an older provider. This replay uses a private copy with only two constants replaced by the reviewed values. No stock repin or default installation change. The stale absolute 0edce47af26f root failed payload inventory with exit 1 and no stdout before dispatch. Selected CPython 3.13.9, launcher, package bytes, imports, ports and historical read passed. Offline build checked 21 compatible packages. No external send, mutation of input refs, migration apply or authorization.

The historical baseline report e1cd9037ff8bfcc7fe18cee6fccb0741fd5eb3018f8e78dae1286b56e0364f5c mapped 9788 of 9801. The fresh report mapped 9798 as expected. Exactly ten full events moved, with ten required blockers removed. The independent refreshed census mapped all 48 additions for 9846 of 9849. In both scans only the three #1158 records stayed opaque. All 52 reservation predicates and their full fingerprint survived. Unknown core.unrecognized.required replacing #1402 line 16 in memory yielded unsupported-required-legacy-event at that origin. This control tests the installed mapper, not a migration attempt. No prediction or freeze credit. Column order is tip, stories, records, mapped, opaque, reserved, reservation digest and blocker results.

## Reproduction

On macOS set D to fresh absolute private scratch, B to trusted CPython 3.13.9 bin, T and P to pinned-code and evidence repositories and STALE to original stale venv. Export them. Put the drivers under D/lab/m1 and create D/{home,tmp,wheels,src}. Run bash build.sh from D/lab/m1. Supply D/inputs.bundle and D/trunk.bundle from git bundle create of the planning and trunk branches containing the pins. Supply D/baseline.map from #1445 (or regenerate via pre-fix 4637c7bc4 inventory_v0 then map_v0 and model_dump_json without newline on historical tip). Run bash stage 1 s1 from D. The stage controller checks live Git refs outside the lab. All installed probes are disconnected. Large raw reports stay private and are represented by exact SHA256 digests and per-record evidence here. Repeat trials use fresh copies, same operator and same build. Independent review is of the submitted evidence, not independent machine execution.

A setup probe at 08:57:22 UTC correctly rejected stale but selected read refused with mismatch read result after 5.155 s. Diagnostic CLI reported integrity-error, inventory alone read 9801. That planning-only copy lacked the mandatory trunk ref resolved by cutover_preview. Added the matching local trunk bundle and ref before both clean runs. No product or oracle change. Both full runs must reach refs unchanged and final UTC. Logs include elapsed, user and system CPU time. The qualification script is bound by hash and reproducible from build.sh.

## File inventory · SHA256

```
eb280614e007d08b79f14f7f822b47050419f4a97f7ab6d7f4492b5094e0ca72  a-1.txt
94d0cfbcdf40ee13347072cb38ef51c7ac875187ce1b24ecfbf9368abd355a64  b-1.txt
d2f47ce2a63d8c0a269627085f1f2e7b3a935a4d3e5acb06e2cae7256bae9e2c  build.sh
84ec7ad518a427f555dfa912cb1310013b3dd2a1b2774a068ae3a8ef1430ba70  check.py
d0e01226e65d4cc77218f16add4eb9837a632f3e53576db8da6714357341af47  packages.txt
b1ad69a9cd71fd619c637efcd552a8c99deecaf54778613a89adffd6b77c1cfa  qualify.py
54ce5d7e864585bc2b7247149067863338f7d55a484295ea90420e5b98c10b0c  run.sh
33ac08f527ffcff7af815570cc555a98433bcba45765fc5e3cc5546b43425f34  stage
dc659738e9f99d08c68e0f1a635958fa97a795f81825192c1326f2f26e827b39  wheels.txt
```

### a-1.txt

```
2026-12-25T08:58:26Z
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
restored .aitm/stories/012/1238/events.jsonl 3 e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5 core.story.updated mapped
restored .aitm/stories/014/1402/events.jsonl 16 1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0 core.story.updated mapped
restored .aitm/stories/014/1438/events.jsonl 3 bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d core.story.updated mapped
restored .aitm/stories/014/1439/events.jsonl 3 59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3 core.story.updated mapped
restored .aitm/stories/014/1440/events.jsonl 3 e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a core.story.updated mapped
restored .aitm/stories/014/1440/events.jsonl 11 8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72 core.story.updated mapped
restored .aitm/stories/014/1441/events.jsonl 3 625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f core.story.updated mapped
restored .aitm/stories/014/1441/events.jsonl 8 ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0 core.story.updated mapped
restored .aitm/stories/014/1442/events.jsonl 3 d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a core.story.updated mapped
restored .aitm/stories/014/1442/events.jsonl 8 0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851 core.story.updated mapped
1ceffa1bd4215a40455e4c72bb43c75fa1520b32 824 9801 9798 3 52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd cutover blockers 0, injected unsupported-required-legacy-event
added .aitm/stories/014/1402/events.jsonl 17 543b0c79e32c5b838184df743412c8d547c9ac7e9a9f8213d2d71e7df629d95a core.children.added mapped
added .aitm/stories/014/1402/events.jsonl 18 7b6d46e3c2bc503bdeb5d94b217cfca61ae6f86c3459d84036bac32e261c79ac core.link.parentage-reconciled mapped
added .aitm/stories/014/1402/events.jsonl 19 7dd20602c6b79c709c6400033eb5a18b3b406618246d5eaedd2210cfaf11b437 core.link.dependency-reconciled mapped
added .aitm/stories/014/1445/events.jsonl 1 0b214d114f1cebb7854e9e3cb2729c9eb04376eea78df1fd05b5b05138292524 core.story.graduated mapped
added .aitm/stories/014/1445/events.jsonl 2 cee3ab005e825c3724be4f94362de47214bda3ae228bafcfc717dadb9a85c7dc core.state.entered mapped
added .aitm/stories/014/1445/events.jsonl 3 d7b4f447ceaa97e783e8e42c1cfcf8cbd7a381dd5b35eccad3f2a9aa4cf4aae4 core.link.parent-set mapped
added .aitm/stories/014/1445/events.jsonl 4 5ad776fba9077354745b419cb28d6de1d45e6e4135d484bda24cfb7461f47a65 core.link.dependency-reconciled mapped
added .aitm/stories/014/1445/events.jsonl 5 bafee244f48a02c11de25e1782d7e4e5f69bd456cad952a20d2c4b42db793697 core.state.entered mapped
added .aitm/stories/014/1445/events.jsonl 6 20f7b96539b2559e01a7d5d14a1548871fe0e4471cc44f883ff1758742b687bd core.state.entered mapped
added .aitm/stories/014/1445/events.jsonl 7 1dcb568cc4a7ebf30420b343af5b7c4b146eff40e0a6ab3475115c96114c0c7f core.state.entered mapped
added .aitm/stories/014/1445/events.jsonl 8 63f0a272061d0cc10a3878d34ce7ef7e9023a6f960d033db610d7f1a8c944eec core.state.entered mapped
added .aitm/stories/014/1445/events.jsonl 9 2a76fb990eb2b1a99007f91de3c6ef4e65de73794bcc16cc586503fd8f15106a core.state.entered mapped
added .aitm/stories/014/1446/events.jsonl 1 20c6f17f8d4b48623a67761cbb8713def2c472c7a3610bd297cf728b9ea30525 core.story.graduated mapped
added .aitm/stories/014/1446/events.jsonl 2 e3b5eba923726390e4d680390e8f1a50f11cb958ee00d0ba4872cd9b4987d412 core.state.entered mapped
added .aitm/stories/014/1446/events.jsonl 3 7d6f869bf416ecc656afb25366a2b332bc6376514c522a2fafb7f47c504e2d9b core.link.parent-set mapped
added .aitm/stories/014/1446/events.jsonl 4 3880b07f964e9156fc6d55ffd7a8df0c1d2020a502ceff761fafa4d1f376ddb4 core.link.dependency-reconciled mapped
added .aitm/stories/014/1446/events.jsonl 5 979cb1734f3251e2553359abca7c9b193df6e08a44824907fabb7dd176c24dd6 core.state.entered mapped
added .aitm/stories/014/1446/events.jsonl 6 db8406a2735ac301c362e56c2f8af913bdaee811af5344fc2b46760ff03f03c0 core.state.entered mapped
added .aitm/stories/014/1446/events.jsonl 7 ec592b13db493efe320db0ac135437556f81c6475dbf5445be0b18b0802194d4 core.state.entered mapped
added .aitm/stories/014/1446/events.jsonl 8 b4611bcfc36f3680291abd533796dbc5e6c1992f9b823b0073458039c2652dbb core.state.entered mapped
added .aitm/stories/014/1446/events.jsonl 9 2a2f7073d0fff553053f16fce9f3f40cb2c48f8def762ce82dbf00034b17fb9f core.state.entered mapped
added .aitm/stories/014/1447/events.jsonl 1 78278f839f89a05fa219b712386fe7a23ee1b11b59a2172d098c06dd63cb67dc core.story.graduated mapped
added .aitm/stories/014/1447/events.jsonl 2 9dadc162bf59d7cb53c975482d34d3a93c24e99fb4e4b5be5d412d8e6674ae81 core.state.entered mapped
added .aitm/stories/014/1447/events.jsonl 3 b32917dab33d8ac2ac4ff243d7600abbf85571d5fa87ec5d786fac739878fb68 core.link.parent-set mapped
added .aitm/stories/014/1447/events.jsonl 4 4218e1c6c1e0f61b42043945f13a6e6447dfea9d89ffd030af4b4cc14cc298ff core.link.dependency-reconciled mapped
added .aitm/stories/014/1447/events.jsonl 5 0f1efd1957bbeedc3395d04d74de1cf5b98785e0178d0aa42f700de86b6a2acf core.state.entered mapped
added .aitm/stories/014/1447/events.jsonl 6 3fc6067db6009c46b8a0ce488035d529d6abfc497c807035c0d739496c020304 core.state.entered mapped
added .aitm/stories/014/1447/events.jsonl 7 624505a42dcf2a11615491d5444d93411fc08282bff40e76e2982123c42c7dd6 core.state.entered mapped
added .aitm/stories/014/1447/events.jsonl 8 b50271f168875832cf63c80861b73abd2adad36a630c11c4a7dbea2634047d8f core.state.entered mapped
added .aitm/stories/014/1447/events.jsonl 9 ce070fe8cb152a8f49212454226fc4a2c9615029289fdd038c74ebf934dddbe9 core.state.entered mapped
added .aitm/stories/014/1448/events.jsonl 1 b81cc1410ab4064847306d8f3b4e191862b094eb42cee2cdc201adf2b32c352a core.story.graduated mapped
added .aitm/stories/014/1448/events.jsonl 2 b12c2f12d0032b136727e0b1ddcb12088e931bfdb45ecbd8208db695914d340e core.state.entered mapped
added .aitm/stories/014/1448/events.jsonl 3 0c3393323160297c57bd2b0da1bdab6ae05003edde698cf4479c29f308495825 core.link.parent-set mapped
added .aitm/stories/014/1448/events.jsonl 4 0037fb0ae9e8502534430a7a2a8199bf0a2f3391a79c5ac733ebb3e02ef912be core.link.dependency-reconciled mapped
added .aitm/stories/014/1448/events.jsonl 5 9199c51ab4b492586550562aa1a189aa96f579bcae24f38050ba171ae82f96dc core.state.entered mapped
added .aitm/stories/014/1448/events.jsonl 6 a6a474bf0857f90faec5011105d73be324ce37dd2a7be9ebf78ed103b53d4d7d core.state.entered mapped
added .aitm/stories/014/1448/events.jsonl 7 65585ca6b9a861f10808fcad921ea83f2a47fadcfc316a152263a056a6c503fd core.state.entered mapped
added .aitm/stories/014/1448/events.jsonl 8 214f1b820761966832456bf8cee0e896c943fa090a3f4424acd5010e78cca51b core.state.entered mapped
added .aitm/stories/014/1448/events.jsonl 9 395a706924ac3f3d48ed8eddea28d809dd9cf196a3df58ab8c29c1885aeea5ec core.state.entered mapped
added .aitm/stories/014/1449/events.jsonl 1 88efd6d890fcad43c93afac43e7f8c6d7598e41ee71d85715f5cbaf79528c79c core.story.graduated mapped
added .aitm/stories/014/1449/events.jsonl 2 4311ffc0e0c6baf92d17dfc467825bf914829a93580930526911f7a0bdafafbb core.state.entered mapped
added .aitm/stories/014/1449/events.jsonl 3 48e0e82f3b6b41405baa661d05128cbe7485b48cd95a9c0539a362fadcf59841 core.link.parent-set mapped
added .aitm/stories/014/1449/events.jsonl 4 aadd4fd6d109be8f12a96490ed7dc1164d6ef240afe6b04e4eeb456043b077c2 core.link.dependency-reconciled mapped
added .aitm/stories/014/1449/events.jsonl 5 e8300a82c78c5b00c47d6b41dcf0eb4e3b98e4bfd0453be07a0849c9c20a4e59 core.state.entered mapped
added .aitm/stories/014/1449/events.jsonl 6 f52a2fc03ffd5bdb912aba8fba3eafa80f3233213ec01298d2200a3782520cc2 core.state.entered mapped
added .aitm/stories/014/1449/events.jsonl 7 3467ac9dfe5215b7d14914c6d38568b01ef198fa2b4b1cf83819f5e1c8135ec9 core.state.entered mapped
added .aitm/stories/014/1449/events.jsonl 8 bcc1a0988e53f79cede6814b1b268a090270648c2f898a663fd44b7858899144 core.state.entered mapped
added .aitm/stories/014/1449/events.jsonl 9 9efeb8bf65e8b13b496a6271f2aaa238c34adfaea7533e59cd4f879117c70aef core.state.entered mapped
51fd0cc3377778235f019bd168a7033289de3f75 829 9849 9846 3 52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd cutover blockers 0, injected unsupported-required-legacy-event
refs unchanged

real	0m24.366s
user	0m22.375s
sys	0m2.754s
2026-12-25T08:58:51Z
```

### b-1.txt (repeated event lines omitted here only)

```
2026-12-25T08:58:51Z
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

real	0m24.115s
user	0m22.308s
sys	0m2.660s
2026-12-25T08:59:15Z
```

### build.sh

```
set -eu
cd "$D"
head=de361838e013d515e5b03465ed770abb936ccf3c
git -C "$T" archive "$head" | tar xf - -C src
uvsafe(){ env -i PATH=/usr/bin:/bin HOME="$D/home" TMPDIR="$D/tmp" UV_CACHE_DIR="$(uv cache dir)" sandbox-exec -p '(version 1)(allow default)(deny network*)' "$(which uv)" "$@" ; }
(cd src; uvsafe build --offline --python "$B/python" --package aitm-core --wheel -o "$D/wheels"
uvsafe build --offline --python "$B/python" --wheel --no-sources packages/aitm-github -o "$D/wheels")
(cd wheels; shasum -a 256 -c ../lab/m1/wheels.txt)
uvsafe venv --offline --python "$B/python" "$D/install"
tail -n +3 lab/m1/packages.txt > deps
uvsafe pip install --offline --link-mode copy --python "$D/install/bin/python" wheels/*.whl -r deps
uvsafe pip check --offline --python "$D/install/bin/python"
sed -e "s/d948ddf54473c4339650adbe1e22c1791306191a/$head/" -e 's/a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa/54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d/' src/tools/qualification/adoption_launcher.py > lab/m1/qualify.py
```

### check.py

```
import sys,subprocess,json,hashlib,sysconfig,zipfile
from pathlib import Path
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration import v0
h,c,d=sys.argv[1:];d=Path(d)
def sha(x):return hashlib.sha256(x).hexdigest()
for w in sorted((d/'wheels').glob('*.whl')):
 p=w.name.split('-')[0]
 with zipfile.ZipFile(w) as z:
  names=[n for n in z.namelist() if n.startswith(p+'/') and not n.endswith('/')]
  assert names and all((d/'src/packages'/p.replace('_','-')/'src'/n).read_bytes()==z.read(n)==(Path(sysconfig.get_path('purelib'))/n).read_bytes() for n in names)
  print(p,len(names),sha(w.read_bytes()))
raw=(d/'baseline.map').read_bytes()
assert sha(raw)=='e044b84b7c252ab07e8f7b0fc112b0065952922a2274d783819cc01b3234ec66'
old=json.loads(raw)
moves=[e for e in old['opaque'] if e['event_type']=='core.story.updated']
assert sorted((e['story'],e['origin']['line']) for e in moves)==[(1238,3),(1402,16),(1438,3),(1439,3),(1440,3),(1440,11),(1441,3),(1441,8),(1442,3),(1442,8)]
old['events']=sorted(old['events']+moves,key=lambda e:(e['origin']['path'],e['origin']['line']))
old['opaque']=[e for e in old['opaque'] if e not in moves]
cuts=[b for b in old['blockers'] if b['affected_operation']=='cutover']
assert sorted((b['path'],b['line'],b['code']) for b in cuts)==sorted((e['origin']['path'],e['origin']['line'],'unsupported-required-legacy-event') for e in moves)
old['blockers']=[b for b in old['blockers'] if b not in cuts]
def key(e):return e.origin.path,e.origin.line,e.origin.raw_digest
def git(*args):return subprocess.check_output(['git',*args])
def verify(t,e,label):
 o=e['origin'];row=git('show',t+':'+o['path']).splitlines(True)[o['line']-1]
 assert sha(row)==o['raw_digest']
 v=json.loads(row)
 assert v.get('type',v.get('event'))==e['event_type']
 if label=='restored':assert v['data']==e['data'] and v['provenance']==e['provenance']
 print(label,o['path'],o['line'],o['raw_digest'],e['event_type'],'mapped')
for t in (h,c):
 data=Path(t+'.1').read_bytes();result=json.loads(data);report=json.loads(result['evidence'][0])
 assert report['input_tip']==t and result['publication']=='not-applicable' and result['local']=='completed'
 i=inventory_v0(t);m=v0.map_v0(i);a=json.loads(m.model_dump_json())
 assert len(m.events)==report['transformations']['event_count'] and len(i.headers)==report['transformations']['story_count']
 assert len(m.opaque)==report['deviations']['opaque_event_count']==3 and a['opaque']==old['opaque'] and [e.story for e in m.opaque]==[1158]*3
 assert a['blockers']==report['deviations']['required']==old['blockers']
 events={key(e):e for e in m.events}
 assert len(i.records)==len(events)+3==len(m.events)+3 and {key(r) for r in i.records}==set(events)|{key(e) for e in m.opaque}
 keys=[]
 for b in m.blockers:
  assert b.affected_operation=='issuance'
  e,=[e for e in m.events if key(e)[:2]==(b.path,b.line)]
  k=e.data['plan_key'];assert k and v0.entry_reserved(m,1445,k)
  keys.append((*key(e),k))
 fingerprint=sha(repr(sorted(keys)).encode())
 assert len(keys)==52 and fingerprint=='58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd' and not v0.entry_reserved(m,1445,'1445-unobserved-control')
 if t==h:
  assert sha(data)=='b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb'
  assert a==old and (len(i.headers),len(i.records),len(events))==(824,9801,9798)
  for e in moves: verify(t,e,'restored')
  base=events
 else:
  assert all(events[k]==e for k,e in base.items())
  adds=set(events)-set(base)
  diff=git('diff','--numstat',h,c,'--','**/events.jsonl').decode().splitlines()
  assert all(line.split()[1]=='0' for line in diff)
  assert len(adds)==sum(int(line.split()[0]) for line in diff)
  for k in sorted(adds):verify(t,events[k].model_dump(mode='json'),'added')
 r=next(x for x in i.records if x.file_story==1402 and x.origin.line==16)
 bad=r.model_copy(update={'envelope':dict(r.envelope,type='core.unrecognized.required')})
 mutant=i.model_copy(update={'records':tuple(bad if x is r else x for x in i.records)})
 stop,=[b for b in v0.map_v0(mutant).blockers if b.affected_operation=='cutover']
 assert (stop.path,stop.line,stop.code)==(r.origin.path,16,'unsupported-required-legacy-event')
 print(t,len(i.headers),len(i.records),len(m.events),len(m.opaque),len(keys),fingerprint,'cutover blockers 0, injected',stop.code)
```

### packages.txt

```
aitm-core
aitm-github
annotated-doc==0.0.7
annotated-types==0.8.0
iniconfig==2.3.1
markdown-it-py==4.3.0
mdurl==0.1.2
packaging==26.4
pluggy==1.7.0
pydantic==2.14.4
pydantic-core==2.50.5
pygments==2.21.0
pytest==9.2.0
rfc8785==0.1.4
rich==15.0.0
ruamel-yaml==0.18.17
ruamel-yaml-clib==0.2.15
shellingham==1.5.4
typer==0.29.3
typing-extensions==4.16.0
typing-inspection==0.4.5
```

### run.sh

```
set -eu
umask 077
A=$D/lab/m1
HIST=1ceffa1bd4215a40455e4c72bb43c75fa1520b32
NOW=51fd0cc3377778235f019bd168a7033289de3f75
V=$D/install
mkdir "$X" "$X/home" "$X/tmp"
cd "$X"
safe(){ env -i PATH=/usr/bin:/bin HOME="$X/home" TMPDIR="$X/tmp" GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file GIT_NO_LAZY_FETCH=1 GIT_TERMINAL_PROMPT=0 sandbox-exec -p "(version 1)(allow default)(deny network*)$extra" "$@"; }
extra=''
iso(){ safe "$V/bin/python" -IB "$@"; }
qual(){ safe "$B/python" -I -S -B -X pycache_prefix=/dev/null "$A/qualify.py" "$1" "$D/wheels"; }
safe git init -q -b planning
safe git bundle unbundle "$D/inputs.bundle" >/dev/null
safe git bundle unbundle "$D/trunk.bundle" >/dev/null
safe git update-ref refs/heads/trunk de361838e013d515e5b03465ed770abb936ccf3c
safe git update-ref refs/heads/planning "$NOW"
test -z "$(safe git remote)"
extra='(deny file-write*)(allow file-write* (literal "/dev/null"))'
before=$(safe git show-ref)
echo "$before"
code=0
qual "$STALE" > stale.out 2> stale.err || code=$?
cat stale.err
test "$code" = 1 && test ! -s stale.out || exit 9
grep -q '"mismatch": "payload inventory"' stale.err
echo "stale exit $code empty stdout"
qual "$V"
for tip in "$HIST" "$NOW"; do
 for n in 1 2; do
  iso "$V/bin/aitm" --json migrate v0 --dry-run --tip "$tip" --planning-branch planning --default-branch trunk > "$tip.$n"
 done
 cmp "$tip.1" "$tip.2"
 shasum -a 256 "$tip.1" "$tip.2"
done
iso "$A/check.py" "$HIST" "$NOW" "$D"
test "$before" = "$(safe git show-ref)"
echo "refs unchanged"
```

### stage

```
set -eu
cd "$D"
test "$(git -C "$T" ls-remote origin refs/heads/trunk|cut -f1)" = de361838e013d515e5b03465ed770abb936ccf3c
test "$(git -C "$P" ls-remote origin refs/heads/planning|cut -f1)" = "$(git -C "$P" rev-parse HEAD)"
git -C "$P" diff --name-only 51fd0cc33 HEAD |grep -v '^.aitm/stories/014/1402/' && exit 7
for trial in a b;do
 for i in $(seq 1 "$1");do
  export X=$D/$2-$trial-$i
  (date -u +%FT%TZ; time bash "$D/lab/m$i/run.sh"; date -u +%FT%TZ) >"$X.log" 2>&1
  tail -5 "$X.log"
 done
done
```

### wheels.txt

```
8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14  aitm_core-0.1.0-py3-none-any.whl
54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d  aitm_github-0.2.0-py3-none-any.whl
```
