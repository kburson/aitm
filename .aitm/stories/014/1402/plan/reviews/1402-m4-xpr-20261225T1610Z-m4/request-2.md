Formal direct XPR kburson/aitm #1402 m4 round 2. Independent Grok 4.7 High reviewer, Codex author/responder. No tools or delegation. Assess exact m4 SHA256 fdf61be510dc9ab0fa213f77d7e575674a8c91fd4d43accd2cfc537a73de69e9 below for material correctness, evidence and scope. Decide independently. Return ACCEPT or REVISE naming kind and exact digest, open finding IDs with reasons or explicitly none, under 400 words. Require all material findings closed. Document reviews precede implementation. Evidence reviews assess whether reported outcomes including any hold are justified.
TARGET START
# #1402 hosted pilot · Local admission evidence · HOLD

2026-12-25 UTC. Acceptance requested only for this first boundary and its disposition. The public hosted milestone remains incomplete. This is the fourth recovery checkpoint of #1402, unrelated to the later clean-clone installation epic #1267.

## Decision

The owner-selected public pair needs an installed plan-entry child issuer that can send one authorized request and recover it without resending. Both disconnected trials stopped that route before consumption. With the same eligible entry the existing operator uses PlanEntryIssuer and Host. Host requires private repository and private Project. The public repository failed first with repository-public. A private repository with public Project isolated project-unavailable at the GraphQL configuration read. Both cases left zero claims, zero issue POSTs and zero issues even on observation. Uncertain alone would not prove that. The private pair control each time committed one claim, sent one simulated POST, persisted one issue, lost the reply and recovered issue 1 by observation with unchanged totals.

The refusal is the expected safety policy. It leaves an unqualified capability, not a failure of the private contract or a general limitation of GitHub, GraphQL or Core. The #1447 public epic grant rejected the story. Inspection of provider source and tools found only the restricted public draft Host specialization. The prior reviewed operator constructs the ordinary Host. No compatible public plan-entry implementation was found in those paths. No assertion about every possible external operator. Previous M2 exercised the public parent only. M3 started from an existing child. Neither satisfies this requirement.

**Disposition.** Stop before provisioning. Proposed minimum decision is to authorize separately tracked work for a narrowly scoped public plan-entry route with the existing installed interface. Keep the default private policy and public epic constraints. Require exact published parent and plan entry, current grant and policy, complete expected inventory including the parent, atomic durable single claim, recheck immediately before the one allowed POST and read-only recovery by matching list and detail. Require negative controls, lost reply and restart. No authorization, new story or implementation follows. After that gate, membership, linking, GraphQL projection, independent actors and the remaining hosted cycle still require qualification. No pilot or production calls, real authority, terminal checks, migration or closure occurred in this probe.

## Reproduction and limits

Use planning intake 1d46ca690e6a7ceb201073e1dc94ba988810bf4d and unchanged trunk de361838e013d515e5b03465ed770abb936ccf3c. Immediately before execution, planning at 66b0498f5 had advanced only by the #1402 document reviews. Prepare D as a fresh private directory with these three driver files in probe/, the operator matching the logged hash at D/pilot_operator.py and a Git archive of packages/aitm-github, packages/aitm-core/src and tools/qualification/adoption_launcher.py from pinned trunk extracted to D/src. S points to the planning story folder, B to trusted CPython 3.13.9 bin, O to the M1 working directory with its pinned installation, wheels, qualifier and disconnected bundles. Export these absolute paths. Run bash probe/run.sh in D. GitHub tests supply the synthetic host, intent and claim, never operational authority. A new local ledger, nonce and window are used per case. Both trials used independent processes. Each observation uses a new read-only issuer in the same process as its dispatch. No claim of a hosted or cold restart. The ledger is real local SQLite. The external server, permit and current facts are fakes. No real parent publication or full CLI delivery is claimed.

The traces show counts as [durable claims, simulated issue POSTs, simulated issues]. CONFIG is a simulated GraphQL query. Cases are repository then Project visibility. Source search lists matching lines from the pinned GitHub package and tools for Host subclasses, visibility methods and issuer classes or PlanEntryIssuer references. The archived local operator remains private, hash-bound to the previously reviewed final copy. Public scripts, source references, result records and times follow. No credentials, nonces or private paths included.

## routes.txt

```
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/host.py:113:    def _repository_visibility(self, row):
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/host.py:116:    def _project_visibility(self, project):
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/host.py:123:        self._repository_visibility(row)
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/host.py:151:            and self._project_visibility(project)
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/issuance.py:39:class _Issuer(ABC):
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/issuance.py:128:class DraftIssuer(_Issuer):
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/issuance.py:142:class PlanEntryIssuer(_Issuer):
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/pilot_draft.py:141:class _PilotHost(Host):
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/pilot_draft.py:150:    def _repository_visibility(self, row):
de361838e013d515e5b03465ed770abb936ccf3c:packages/aitm-github/src/aitm_github/pilot_draft.py:157:    def _project_visibility(self, project):
```

## run.sh

```
set -eu
umask 077
cd "$D"
cmp "$S/plan/rerun/m1/qualify.py" "$O/lab/m1/qualify.py"
(cd "$O/wheels"; shasum -a 256 -c "$S/plan/rerun/m1/wheels.txt")
sed -e 's/d948ddf54473c4339650adbe1e22c1791306191a/de361838e013d515e5b03465ed770abb936ccf3c/' -e 's/a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa/54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d/' src/tools/qualification/adoption_launcher.py |cmp - "$O/lab/m1/qualify.py"
shasum -a 256 pilot_operator.py src/packages/aitm-github/tests/{test_issuance,test_host,test_backlog}.py
export STALE=$(dirname "$(dirname "$(realpath "$(which aitm)")")")
for trial in a b; do
 date -u +%FT%TZ
 export X=$D/$trial
 time D="$O" bash "$D/probe/select.sh"
 (cd "$X"; time env -i HOME="$X/home" TMPDIR="$X/tmp" PATH=/usr/bin:/bin GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file GIT_TERMINAL_PROMPT=0 sandbox-exec -p '(version 1)(allow default)(deny network*)' "$O/install/bin/python" -IB "$D/probe/check.py" "$D" "$O")
 date -u +%FT%TZ
done
```

## select.sh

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
```

## check.py

```
import hashlib,json,sqlite3,sys,time,uuid,zipfile,sysconfig
from pathlib import Path
from aitm_github import issuance,host,pilot_draft
from aitm_github.source import digest
from aitm_core.cli import app
d,o=map(Path,sys.argv[1:])
def sha(b):return hashlib.sha256(b).hexdigest()
assert sys.version_info[:3]==(3,13,9) and Path(sys.prefix)==o/'install'
for w in sorted((o/'wheels').glob('*.whl')):
 p=w.name.split('-')[0]
 with zipfile.ZipFile(w) as z:
  names=[n for n in z.namelist() if n.startswith(p+'/') and not n.endswith('/')]
  assert names and all((d/'src/packages'/p.replace('_','-')/'src'/n).read_bytes()==z.read(n)==(Path(sysconfig.get_path('purelib'))/n).read_bytes() for n in names)
  print(p,len(names),sha(w.read_bytes()))
assert sha((d/'pilot_operator.py').read_bytes())=='eee6a6b6c8203454ca0feed642ee24881b15d15978f53aa08b8dbfa126238ce3'
sys.path.extend([str(d),str(d/'src/packages/aitm-github/tests')])
import pilot_operator as op,test_issuance as fx
assert Path(op.__file__)==d/'pilot_operator.py'
for m in (issuance,host,pilot_draft,app):assert Path(m.__file__).is_relative_to(sys.prefix)
print('installed origins verified, operator',sha(Path(op.__file__).read_bytes()))
def trial(name,repo_public,project_public,expected):
 s=fx.Server();scope=fx.scope()
 s.repo.update(private=not repo_public,visibility='public' if repo_public else 'private')
 s.project.update(public=project_public)
 req,claim=fx.entry_request(s)
 t=req.intent
 assert t.shared and t.kind=='story' and t.parent==t.source.parent==478 and t.finalization.kind=='core.graduation.plan-entry'
 assert t.source.semantic_key==req.key==claim.key and claim.generation==1 and claim.prior is None and claim.origin_digest is None
 path=Path.cwd()/(name+'.db');run=uuid.uuid4().hex
 nonce=op.initialize(path,scope,run)
 key='plan-entry:'+req.key
 marker=digest(['github.plan-entry/v1',scope.project,scope.actor_id,req.model_dump(mode='json'),claim.token])
 payload=dict(title='AITM story '+req.key[:12],body='<!-- aitm.plan-entry/v1 '+marker+' -->')
 request=digest([scope.repository_id,scope.project,'POST','repos/'+scope.repository+'/issues',payload])
 def permit(k,v):
  assert (k,v)==(key,request)
  s.claims[k]=v
  return True
 w=op.Window(path,scope,run,nonce,int(time.time())+600,s,lambda subject:subject==t,permit)
 def counts():
  with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as db:
   rows=db.execute('select k,request from claims').fetchall()
  assert rows in ([],[(key,request)])
  return [len(rows),len(s.sent),len(s.rows)]
 before=counts();assert before==[0,0,0]
 adapter=op.issuer(w,t)
 assert type(adapter) is issuance.PlanEntryIssuer and type(adapter.host) is host.Host and adapter.allows(t)
 try:pilot_draft.PilotGrant(scope,t,'a'*64,w.expires)
 except ValueError as e:assert str(e)=='Invalid public epic grant'
 else:raise AssertionError
 try:adapter.host.check();reason='ok'
 except host.Unavailable as e:reason=e.reason
 assert reason==expected and counts()==before
 s.lose=True
 a=time.monotonic()
 result=adapter.dispatch(req,claim)
 mid=counts();b=time.monotonic()
 observed=op.issuer(w,t,observe=True).observe(req,claim).result
 end=counts();c=time.monotonic()
 assert result.status=='uncertain' and result.issue is None
 issue=observed.issue.number if observed.issue else None
 if expected=='ok':
  assert end==mid==[1,1,1] and issue==1 and s.sent==[payload] and s.rows[0]['body']==payload['body']
 else:assert end==mid==before and issue is None and not s.claims
 calls=[('CONFIG' if path=='graphql' and data['query']==host.CONFIG else method+' '+path) for method,path,data in s.calls]
 assert calls.count('POST repos/'+scope.repository+'/issues')==end[1]
 print(json.dumps(dict(case=name,eligible=True,epic_grant_rejected=True,host=reason,before=before,dispatch=result.status,mid=mid,observe=observed.status,issue=issue,after=end,dispatch_ms=round(1000*(b-a),3),observe_ms=round(1000*(c-b),3),calls=calls,request=request)))
trial('private-private',False,False,'ok')
trial('private-public',False,True,'project-unavailable')
trial('public-public',True,True,'repository-public')
```

## results.txt

```
aitm_core-0.1.0-py3-none-any.whl: OK
aitm_github-0.2.0-py3-none-any.whl: OK
eee6a6b6c8203454ca0feed642ee24881b15d15978f53aa08b8dbfa126238ce3  pilot_operator.py
3cb6f4b1ca357d07a0fbcce4e0139b8f60f2694167925e2c6e4fced1711b5d1a  src/packages/aitm-github/tests/test_issuance.py
c2e57aa8c2f8dfcd935e75db4adf9d48ca7bb6a94471185743d4a6f616bf2d58  src/packages/aitm-github/tests/test_host.py
65ba61f856b6d1e1731ab5dba2413f411eb4483bbd1743c9c77b763744197f83  src/packages/aitm-github/tests/test_backlog.py
2026-12-25T16:18:21Z
51fd0cc3377778235f019bd168a7033289de3f75 refs/heads/planning
de361838e013d515e5b03465ed770abb936ccf3c refs/heads/trunk
{"expected_build": "de361838e013d515e5b03465ed770abb936ccf3c", "mismatch": "payload inventory"}
stale exit 1 empty stdout
{"build": "de361838e013d515e5b03465ed770abb936ccf3c", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "e9ea62877f449eb1548f9748678fd59bfb6826581f8510c3ff06c1e9587e3a9c", "location": "e7da74964e74abb4346c430e0459d1af381943c99a1adec06f8b90d79d1d1b38", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d"}}

real	0m5.483s
user	0m5.633s
sys	0m0.869s
aitm_core 291 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
aitm_github 24 54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d
installed origins verified, operator eee6a6b6c8203454ca0feed642ee24881b15d15978f53aa08b8dbfa126238ce3
{"case": "private-private", "eligible": true, "epic_grant_rejected": true, "host": "ok", "before": [0, 0, 0], "dispatch": "uncertain", "mid": [1, 1, 1], "observe": "issued", "issue": 1, "after": [1, 1, 1], "dispatch_ms": 3.314, "observe_ms": 1.81, "calls": ["GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "POST repos/example/aitm-m2-524-fixture/issues", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100", "GET repos/example/aitm-m2-524-fixture/issues/1"], "request": "cd25703a7fbd01e3bef8c5192cf146ce367919241c6265f56587dfd99d438770"}
{"case": "private-public", "eligible": true, "epic_grant_rejected": true, "host": "project-unavailable", "before": [0, 0, 0], "dispatch": "uncertain", "mid": [0, 0, 0], "observe": "uncertain", "issue": null, "after": [0, 0, 0], "dispatch_ms": 1.01, "observe_ms": 1.385, "calls": ["GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG"], "request": "cd25703a7fbd01e3bef8c5192cf146ce367919241c6265f56587dfd99d438770"}
{"case": "public-public", "eligible": true, "epic_grant_rejected": true, "host": "repository-public", "before": [0, 0, 0], "dispatch": "uncertain", "mid": [0, 0, 0], "observe": "uncertain", "issue": null, "after": [0, 0, 0], "dispatch_ms": 0.551, "observe_ms": 0.933, "calls": ["GET repos/example/aitm-m2-524-fixture", "GET repos/example/aitm-m2-524-fixture", "GET repos/example/aitm-m2-524-fixture"], "request": "cd25703a7fbd01e3bef8c5192cf146ce367919241c6265f56587dfd99d438770"}

real	0m0.644s
user	0m0.514s
sys	0m0.079s
2026-12-25T16:18:27Z
2026-12-25T16:18:27Z
51fd0cc3377778235f019bd168a7033289de3f75 refs/heads/planning
de361838e013d515e5b03465ed770abb936ccf3c refs/heads/trunk
{"expected_build": "de361838e013d515e5b03465ed770abb936ccf3c", "mismatch": "payload inventory"}
stale exit 1 empty stdout
{"build": "de361838e013d515e5b03465ed770abb936ccf3c", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "e9ea62877f449eb1548f9748678fd59bfb6826581f8510c3ff06c1e9587e3a9c", "location": "e7da74964e74abb4346c430e0459d1af381943c99a1adec06f8b90d79d1d1b38", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d"}}

real	0m5.144s
user	0m5.559s
sys	0m0.822s
aitm_core 291 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
aitm_github 24 54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d
installed origins verified, operator eee6a6b6c8203454ca0feed642ee24881b15d15978f53aa08b8dbfa126238ce3
{"case": "private-private", "eligible": true, "epic_grant_rejected": true, "host": "ok", "before": [0, 0, 0], "dispatch": "uncertain", "mid": [1, 1, 1], "observe": "issued", "issue": 1, "after": [1, 1, 1], "dispatch_ms": 3.382, "observe_ms": 1.951, "calls": ["GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "POST repos/example/aitm-m2-524-fixture/issues", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture/issues?state=all&per_page=100", "GET repos/example/aitm-m2-524-fixture/issues/1"], "request": "cd25703a7fbd01e3bef8c5192cf146ce367919241c6265f56587dfd99d438770"}
{"case": "private-public", "eligible": true, "epic_grant_rejected": true, "host": "project-unavailable", "before": [0, 0, 0], "dispatch": "uncertain", "mid": [0, 0, 0], "observe": "uncertain", "issue": null, "after": [0, 0, 0], "dispatch_ms": 0.924, "observe_ms": 1.352, "calls": ["GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG", "GET repos/example/aitm-m2-524-fixture", "GET user", "CONFIG"], "request": "cd25703a7fbd01e3bef8c5192cf146ce367919241c6265f56587dfd99d438770"}
{"case": "public-public", "eligible": true, "epic_grant_rejected": true, "host": "repository-public", "before": [0, 0, 0], "dispatch": "uncertain", "mid": [0, 0, 0], "observe": "uncertain", "issue": null, "after": [0, 0, 0], "dispatch_ms": 0.606, "observe_ms": 1.545, "calls": ["GET repos/example/aitm-m2-524-fixture", "GET repos/example/aitm-m2-524-fixture", "GET repos/example/aitm-m2-524-fixture"], "request": "cd25703a7fbd01e3bef8c5192cf146ce367919241c6265f56587dfd99d438770"}

real	0m0.575s
user	0m0.504s
sys	0m0.064s
2026-12-25T16:18:33Z
```

## Planning refs and intake delta

Two distinct Git contexts. The outer planning checkout and remote were 66b0498f59b4bfdd02813eb224e58f57e5f6e24f before execution. The intake was 1d46ca690e6a7ceb201073e1dc94ba988810bf4d. Codex checked ls-remote and diff --name-only against intake immediately before preparing the probe. Below is the reproduced immutable comparison. The disconnected launcher check alone used the M1 bundle with local refs/heads/planning explicitly set to 51fd0cc3377778235f019bd168a7033289de3f75 as shown in select.sh and both logs. That pin is an ancestor of intake and was chosen for identical M1 inputs. Its historical read targets 1ceffa1bd4215a40455e4c72bb43c75fa1520b32. No claim to scan the outer planning tip. The provider test uses a synthetic intent and no planning scan.

```
66b0498f59b4bfdd02813eb224e58f57e5f6e24f Record #1402 plan XPR round 1 and evidence
59eb4fedd3dba0681035fa7366396c95defd8b05 Record #1402 design XPR round 1 and evidence
1d46ca690e6a7ceb201073e1dc94ba988810bf4d Record #1402 cumulative results, review method and costs
04a703811eb53dfc35ba5949bb7217ca4bab5a09 Record #1402 m3 XPR round 1 and evidence
89c14317fb92688386eccbebf4da241f4f17830d Record #1402 m2 XPR round 1 and evidence
d19f508c0223c2d907a1efb6b52bbc194a0f9c1e Record #1402 expanded disconnected dry-run reports and exact reconstruction
453c19cb5659900442eec3595d5ffad2de9ef4bc Record #1402 m1 XPR round 1 and evidence
4cfb66626c3786b3a0b7d13a0904838b28aa37a2 Record #1402 plan XPR round 3 and evidence
396e7bb905b123526d3e4a75a23c4b4c607077ce Record #1402 plan XPR round 2 and no-op clarification
66dacb5e8db3dde2dc43ee3884487019c6c435b2 Record #1402 design XPR round 2 and evidence
c1ec990abaa20654380a2c27f07308c5fcc02de6 Record #1402 plan XPR round 1 and response
1f9cae80ca5a46681386d1c74d92cf8376c28724 Record #1402 design XPR round 1 and response
A	.aitm/stories/014/1402/design/m4.md
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/SHA256SUMS
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/author-response-1.md
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/end-1.txt
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/portable/author-response-1.md
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/portable/patch-000.diff
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/portable/patch-001.diff
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/portable/review-manifest.md
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/portable/reviewer-response-1.md
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/request-1.md
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/reviewer-response-1.md
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/run-1.json
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/start-1.txt
A	.aitm/stories/014/1402/design/reviews/1402-design-xpr-20261225T1610Z-m4/validation.txt
M	.aitm/stories/014/1402/plan/delivery-checklist.md
A	.aitm/stories/014/1402/plan/m4.md
A	.aitm/stories/014/1402/plan/m4/index.md
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/SHA256SUMS
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/author-response-1.md
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/end-1.txt
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/portable/author-response-1.md
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/portable/patch-000.diff
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/portable/patch-001.diff
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/portable/review-manifest.md
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/portable/reviewer-response-1.md
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/request-1.md
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/reviewer-response-1.md
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/run-1.json
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/start-1.txt
A	.aitm/stories/014/1402/plan/reviews/1402-plan-xpr-20261225T1610Z-m4/validation.txt
```
TARGET END
Owner directed #1402 milestone 4 with the same formal direct XPR as M1-3, hosted board verification first (done via GraphQL), GraphQL for Project management, specific approval before live operations. Planning base 1d46ca690e6a7ceb201073e1dc94ba988810bf4d. No new story, product changes or pilot authority. Direct formal XPR supersedes broker rule. Scope of evidence review is the bounded gate actually run, including justified HOLD.
# #1402 · Evidence for native adoption

December 23, 2026 · Trunk 2c4ce949be8032b184e0e74c2d11653437c16e1b · Owner decision supersedes the #1176 prerequisite only. [Original design](../../../012/1243/design/self-adoption.md) including all fourteen obligations remains binding. Preserve the old manual closures. No new exceptions.

## What counts

An already approved manual merge may supply only the delivery input. Independently authenticate repository, numbered PR, literal target and base, exact head and tested merge parents or equivalent reviewed content, applicable rules, authorized review and CI issuer, run and attempt at decision time. Verify the actual merge, parents, resulting tree, target history and native links independently. Reject ambiguity, stale approval, unidentified actors or mismatch. Keep automated PR mutations disabled throughout. No bypass, direct landing or PR-free substitution. Keep #1176 separate.

Use Core's existing traversal and immutable records. Compare the full expected ordered phases and identifiers from the accepted workflow and the installed fourteen-entry library against actual decisions for each terminal operation. Require mandatory terminal validation separately. Require one passing result per obligation in order with corresponding comparisons, authenticated evidence, exceptions only as allowed in the original policy and fresh independent observations. Never accept a self-supplied digest, status, fixture or guard count alone. Verify the close receipt, publication and acknowledgement against both the original parent and the current snapshot. Require no unresolved work, drift or stale revision. Reverify descendant proofs and current child values without mutation for the parent.

Bind signed inputs and receipts to the approved wheel hashes, launcher and import paths, installation, repo and project IDs, item, subject, actor, permissions, policy and workflow digests, graph, generation, cycle, operation, evidence cutoff, exact source and planning refs. Verify issuer identity and scope independently of the candidate, write path and editable fields. Deny missing, replayed, foreign, expired or contradictory claims. Use distinct writer, evidence reader and independent reviewer roles. Preserve original evidence across restarts. A cooperative single Mac cannot establish hostile-writer exclusion. Hold when the required authority cannot be shown.

## Operational boundaries

1. Local qualification first. Establish the minimum missing behavior using isolated fakes and the actual installed packages. Keep generic configurable profiles intact. No source work until a bounded plan and JIT pass independent review. Split any work over four agent-hours into separately estimated and approved units before pickup. No automatic authorization for new children.
2. Under a fresh resource-specific grant only, create a private native parent and leaf outside the bootstrap set. Enter parent Dev first. Prove a missing guard blocks before irreversible effects. Capture one complete installed leaf delivery, pending-response recovery by observation without resending, publication, audit and first-cycle blocker accuracy including unrelated impediments. See the [first-cycle amendment](#first-cycle-amendment). Prove a stale child blocks the parent, then verify current aggregate delivery. Inject drift, missing receipts and lost replies at each effect. Keep partial state pending until reconciled. Require independent evidence review and a tested backup restore. Stop writers, archive and verify cleanup under the approved resource policy.
3. The provider refuses live sends. Retain that default. Any production-capable change needs its own reviewed implementation and qualification. Bind authority at each effect to a narrowly approved operation, current writer, exact target, expected prior state, expiry and stop. Never relabel production as a pilot. Refuse operations without enforceable conditions except for the bounded [first-cycle amendment](#first-cycle-amendment). Do not transfer synthetic grants or credentials.
4. Before freezing, classify a fresh full inventory including the 52 issuance reservations, prove deterministic prediction, failed and resumed migration and byte-equivalent restoration on disconnected copies. Require an independently accepted exact package, signed recovery plan, and explicit window for the exact live resources and actions. Suppress competing writers, verify unchanged inputs and repeat inventory under freeze. Use expected-tip publication only. Stop on drift or unknown effects, reconcile by observation, and restore only under approved recovery authority against known state. Preserve remote history and external effects. Reverify before releasing suppression.
5. Require the approved real launcher, actual repository and private Project 24, migrated history, native parent and leaf proofs, fresh readbacks, recovery and independent signed audit on the real installation. Use separately approved non-bootstrap subjects. No trial or cutover authority follows from this document. Keep #1260 in Planning until verified adoption, then renew its plan and JIT before native-only Dev.

## First-cycle amendment

Owner-approved 2026-12-23T14:49:53Z under #1402. [Earlier design](https://github.com/kburson/aitm/blob/25408b30936fe3ca03ee4ea51e62e32c13df1373/.aitm/stories/014/1402/design/adoption.md). Decision source SHA-256 39753ca4f746d41f99747fc398fa6deb42030980910c5f436a1a06d611061747. This supersedes conflicting first-adoption clauses in #1243, the #1421 amendment and the prior pilot plan only within the following limits. Earlier closures and evidence stand.

### First delivery

Prove that an incomplete close is blocked before irreversible effects and that interrupted first delivery recovers by observation without duplicate sends. Qualify one delivered cycle per native leaf and parent. Keep delivered reopen, reversal, restoration of blockers on reopen and a second cycle disabled until independently qualified. Preserve the original delivery history. A disputed close holds affected work.

A mistaken close can require a separately authorized correction. The signed prior cycle remains intact. Retain validation of missing and stale child proof, all fourteen ordered checks per subject, separate mandatory terminal validation, interruption recovery and current independent readbacks.

### Single-writer exception

Where GitHub offers no conditional update, allow one authorized writer in a bounded window to project verified native facts to explicitly enumerated pilot targets. Require separate explicit approval before applying this exception to any real target. Record the exact operation, actor, prior value, intended value and readback. Recheck immediately before sending, stop other known writers, verify independently after each effect and audit again after publication. On drift, unknown outcome or missing receipt, hold the affected operation and reconcile by observation. Never retry blindly or accept a matching display alone as delivery proof.

Maximum scope is issue closure and the specific status, disposition, Actual, coverage, Cost, owner revision and derived blocker fields required by the accepted workflow. Exclude rank, priority, issue bodies, dependency declarations, PR mutations, source refs, native evidence and migration. Do not overwrite mixed-owner values or unknown blockers. A target without a verified source and exclusive operational ownership stays blocked. This exception **reduces concurrency assurance** even with all checks. An edit between the last comparison and the write can disappear without detection, even after successful readback. Issue and board may temporarily diverge. Defer on discrepancies. Keep operator intervention limited to exceptions. Never infer delivery from a manual edit.

### Disposable pilot only

For the disposable private repository only, allow independently documented exact-head approval, exact CI, manual merge and independent verification of the resulting parents, tree and target in place of unavailable host enforcement. Keep all available rules. Hold on missing evidence or unexpected writes. This does not clear the separate installed planning-branch readiness check. Never report manual status as applied protection.

An unauthorized landing may be discovered only afterward. Discard the run, retain the evidence and stop. No relaxation of real-repository controls. Automated PR mutations remain disabled. This decision grants no execution, repair, resource creation, freeze, cutover or real write authority.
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
# #1402 M4 · Hosted qualification of a native parent and plan-entry child

## Decision and scope

The December 25 GraphQL read of Project 24 confirms Dev, rank 349, no Blocked-By value, nine Done children and seven Done prerequisites. That board is outside the pilot. M1–3 passed on de361838e013d515e5b03465ed770abb936ccf3c. Those runs established a public parent, a signed reader and a synthetic repair of an existing child. None created a public plan-entry child. M4 needs a continuous installed history on a new public disposable GitHub repository and public user Project with synthetic content. Preserve #1402 Dev until the full adoption contract is met. No M5, new stories, product changes, operational rights or automated PR actions.

## Admission before any resource request

Use the existing installed interfaces and check the previously reviewed local operator. Test the public child route first, since without it provisioning cannot achieve the outcome. Require a valid approved shared story intent with exact plan-entry source, parent, finalizer, matching generation-one claim and target, passing issuer eligibility and reaching an authorized send on a public pair. Demand observed recovery of the same issue without resend before credit. Compare identical private controls and public visibility variations. A policy refusal is a safe result and a capability hold for this route. Distinguish this from a mandatory security regression such as an unapproved effect. Do not infer general GitHub or Core limitations from a single adapter. Search for existing alternatives. Do not reinterpret a public response as private, route children through the epic issuer, replace installed policy, manually seed subjects, or silently add a new issuer. Stop at the first proven unmet boundary and submit exact evidence and a minimum decision. A hold does not qualify M4.

## Required hosted outcome after admission and specific grants

Separate trusted coordinator, scoped sole writer, independently authenticated read-only observer, evidence signer and independent reviewer. Pin exact launcher and wheel payloads, policy, workflow, identities, rights, grant validity, graph, generation, cycle, refs, item and expected values. Refuse stale, missing, partial or conflicting facts. Never use broad owner authority as the operational writer. Manage Project schema, membership, fields and readbacks through GraphQL. Require actual viewer checks and signed current evidence on populated rows. Keep any provisioning and retirement rights separate. An approved private backup, tested restoration, abort and non-destructive retirement plan must precede creation. Never revive the previous pilot.

Use one native epic, one native plan-entry child, a waiting dependent and unrelated blocker control. Keep the pilot strictly separate from real backlog data. Require published reservations and generation-one dispatch claims, durable single consumption keyed by semantic identity, full inventory, unique exact actor and marker readback, no hidden retries, independent signed acknowledgement and fresh eligibility. Lose a committed response, retain pending while unobserved and resume cold by observation only. Verify parent Dev before child Dev. Use approved design, plan, JIT and exact source binding. Verify actual graph and blocker accuracy before and after leaf closure. Only the leaf dependency may clear on the waiting item.

An authorized manual PR and merge in the disposable repository supply delivery input only. Require independent exact-head review including fresh Grok XPR, applicable SAR and CI, tested parents, tree, actual target and landing. Keep planning protection and installed readiness mandatory. Do not extend the private manual protection exception to a public resource. Verify deliberately missing mandatory guard and stale child holds before irreversible effects. For child then parent require all fourteen current ordered comparisons, mandatory terminal validation, native close, publication, signed acknowledgement, fresh independent readbacks and aggregate descendant verification. No lifecycle credit for display values. No reopen, reversal or second cycle.

Every approved effect must recheck current authority, exact prior, target and expiry immediately before send. Prefer enforceable conditions. Only separately authorized reconstructible projections under the existing bounded exception may rely on cooperative exclusion. Record residual lost-update risk. Independently verify effects and audit again after publication. Stop writers on drift, ambiguity, missing receipt, unexpected cost or expiry. Preserve the ledger and reconcile by observation only. Exercise interruption recovery and verify no duplicate effects. Require signed audit, archive, verified retirement and independent Grok XPR on exact evidence. Never claim real adoption from this pilot.
# #1402 M4 · Execution plan and first admission check

Codex owns execution. Freeze trunk de361838e013d515e5b03465ed770abb936ccf3c and planning intake 1d46ca690e6a7ceb201073e1dc94ba988810bf4d. Confirm only scoped evidence advanced planning and recheck trunk before running. First bounded assessment up to four active agent-hours including reviews. No product edits, new stories, hosted pilot calls, real credentials, provisioning, grants, PRs, Project updates, migration or closure. Project 24 readback already authorized and completed via GraphQL. Use ordinary Git for scoped evidence only.

## Local admission

1. Obtain independent direct Grok 4.7 High XPR on exact design and plan before probe implementation. Prepare a private isolated workspace with empty inherited environment, fresh home, macOS sandbox network denial, Python 3.13.9 -IB, file-only Git and no prompts. Use the M1–3 noneditable installation. Recheck the approved private qualifier and exact source against Git, the stale refusal and selected launcher receipt on disconnected copies with local trunk and historical planning objects. Match package inventory and bytes to approved wheels Core 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 and GitHub 54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d. Require installed origins. Preserve all old stores.
2. Inspect existing issuer and Host routes in the pinned tree and prior operator. Use only a private copy of final/pilot_operator.py SHA256 eee6a6b6c8203454ca0feed642ee24881b15d15978f53aa08b8dbfa126238ce3. Supply test_issuance.entry_request and Server from matching trunk tests as synthetic inputs only. Preserve the real installed PlanEntryIssuer, Host and operator. Use fresh owner-only SQLite ledger, nonce, exact target and intent callbacks per case. No real authority. Direct provider tests isolate visibility before trying native execution. They cannot establish a full published history.
3. Run two fresh process trials. In each use a private pair positive control first, a private repository with public Project to isolate the second gate and the required public pair. Hold other inputs equivalent. Collect Host.check reason separately, require issuer.allows and matching generation-one reservation, then dispatch once with fake issue POST configured to persist and lose reply. Observe through read-only issuer with the same ledger and original claim. Require the private control to demonstrate one durable consumption, one POST, uncertainty and one recovered issue without resend. For public capability require the same result on the public pair through a supported explicitly scoped route. Ordinary private Host must still refuse public inputs before claim, with zero writes or recovered identity. Verify that the public epic grant rejects the child. Inventory actual calls, ledger rows and independent fake state before and after. Never equate uncertain with a send. Distinguish a harness fault by the private control, and investigate only within this gate. Preserve failed attempts.
4. If no existing qualifying public route is found, stop before resource requests. Retain expected and observed boundary, exact pins, controls, elapsed and CPU times, effect and recovery counts, limitations and smallest proposed decision. Obtain a fresh independent Grok XPR for the exact evidence, including any hold. Record all rounds under #1402, verify portable reconstruction and policy, publish sanitized records and recheck remote hashes. Manual assurance only. A documentation or evidence acceptance cannot authorize operations. Changes require renewed exact review, 20 rounds per review.

## Conditional continuation only after passing admission

Before asking for setup, verify the remaining installed operator paths for membership, linking, projections, signing, permissions, protected planning and terminal recovery on disconnected fixtures. Rerun M1–3 on the candidate before hosted qualification. Require separate reviewed JIT with exact resource names, actors, UTC bounds, zero incremental spend unless explicitly approved, abort and retirement rights, backup destination and tested restore. First request only a named setup window. No collision reuse. After provisioning, check actual IDs, field and option schema via GraphQL, independent viewer access, single-writer isolation, installed planning readiness, protection and backup again. Bind separate execution authorization to exact IDs and allowed effects. Hold on missing authority or mismatch.

Execute the design's single continuous cycle only under these grants. Use one new disposable pair, four synthetic issues and items at most, explicit parent and blocker edges, one separately authorized manual PR, exact CI and independent merge verification. Exercise pending restart, signature and guard refusals, current fourteen-check results and terminal checks on both subjects. Verify cleanup on success or abort under prior explicit retirement authority. Preserve independent signed proof and obtain fresh exact evidence review. No automatic extension of scope or expiry.
"""Opt-in Core identity port for one approved shared root or plan entry in a disposable scope."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import ClassVar

from aitm_core.models.identity import DraftSource
from aitm_core.models.plan_entry import PlanEntrySource
from aitm_core.providers.backlog import (
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
)
from aitm_core.providers.identity import DispatchClaim, DispatchObservation

from .backlog import INVALID, Backlog
from .host import Host, Unavailable
from .source import digest


def _payload(namespace, scope, reservation, claim):
    key = digest(
        [
            f"github.{namespace}/v1",
            scope.project,
            scope.actor_id,
            reservation.model_dump(mode="json"),
            claim.token,
        ]
    )
    return key, dict(
        title=f"AITM {reservation.intent.kind} {reservation.key[:12]}",
        body=f"<!-- aitm.{namespace}/v1 {key} -->",
    )


@dataclass(frozen=True, slots=True)
class _Issuer(ABC):
    """Opt in through installed Core main for a single scoped invocation.

    Core owns the published reservation and claim. The coordinator must pin
    the target, provide complete reads and a durable, atomic Host.claim that
    consumes each key once before sending. The exchange must never retry POST.
    Missing evidence can leave a claim pending indefinitely.
    """

    host: Host
    approved: GraduationIntent
    active: Callable[[], bool]

    namespace: ClassVar[str]

    @abstractmethod
    def _accepts(self, intent: GraduationIntent) -> bool: ...

    def allows(self, intent: GraduationIntent) -> bool:
        return (
            intent.issuer == self.issuer
            and intent.shared
            and self._accepts(intent)
            and intent.delivery_target is not None
            and intent.delivery_target.repository == self.host.scope.repository
            and self.approved.model_copy(update={"operation_id": intent.operation_id})
            == intent
            and self.active() is True
        )

    @property
    def issuer(self):
        return Backlog(self.host).issuer

    def dispatch(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> IdentityResult:
        return self._issue(reservation, claim, send=True)

    def observe(
        self, reservation: IdentityReservation, claim: DispatchClaim
    ) -> DispatchObservation:
        return DispatchObservation(
            claim=claim.token, result=self._issue(reservation, claim, send=False)
        )

    def _issue(self, reservation, claim, *, send):
        intent = reservation.intent
        scope = self.host.scope
        backlog = Backlog(self.host)
        if not (
            self.allows(intent)
            and reservation.key == intent.source.semantic_key == claim.key
            and claim.generation == 1
            and claim.prior is None
            and claim.origin_digest is None
        ):
            return IdentityResult(reservation=reservation, status="unsupported")

        key, payload = _payload(self.namespace, scope, reservation, claim)
        marker = payload["body"]
        try:
            self.host.check()
            ref = backlog._find(marker)
            if send and ref is None:

                def claim_once(key, request):
                    return self.active() is True and self.host.claim(key, request)

                replace(self.host, claim=claim_once)._effect(
                    self.namespace + ":" + reservation.key,
                    "POST",
                    f"repos/{scope.repository}/issues",
                    payload,
                )
                ref = backlog._find(marker)
            if ref is not None:
                return IdentityResult(
                    reservation=reservation, status="issued", issue=ref, evidence=(key,)
                )
        except (Unavailable, OSError, *INVALID):
            # Even a timeout may follow a successful create. Only observe on resume.
            pass
        return IdentityResult(
            reservation=reservation, status="uncertain", evidence=("observe-only",)
        )


@dataclass(frozen=True, slots=True)
class DraftIssuer(_Issuer):
    """Bind draft_issuer for graduate and graduate resume."""

    namespace = "draft"

    def _accepts(self, intent: GraduationIntent) -> bool:
        return (
            intent.parent is None
            and isinstance(intent.source, DraftSource)
            and intent.finalization is None
        )


@dataclass(frozen=True, slots=True)
class PlanEntryIssuer(_Issuer):
    """Bind plan_entry_issuer for decompose and graduate resume."""

    namespace = "plan-entry"

    def _accepts(self, intent: GraduationIntent) -> bool:
        finalizer = intent.finalization
        return (
            isinstance(intent.source, PlanEntrySource)
            and intent.parent == intent.source.parent
            and intent.kind in ("story", "defect")
            and finalizer is not None
            and finalizer.kind == "core.graduation.plan-entry"
            and finalizer.version == 1
        )
"""Explicit installed Core port for one synthetic public disposable epic.

The trusted operator supplies the grant independently of the command, complete
exclusive reads, non-retrying transport, published-fact verification and a
single durable atomic consume/read ledger across restarts. No hosted defaults.
"""

import re
from collections.abc import Callable
from dataclasses import asdict, dataclass, field

from aitm_core.providers.backlog import GraduationIntent, IdentityResult
from aitm_core.providers.identity import DispatchObservation

from .backlog import INVALID
from .host import Host, Scope, Unavailable, check
from .issuance import DraftIssuer, _payload
from .source import digest, positive


@dataclass(frozen=True)
class PilotGrant:
    scope: Scope
    approved: GraduationIntent
    policy: str
    expires: int

    def __post_init__(self):
        target = self.approved.delivery_target
        if not (
            self.approved.kind == "epic"
            and target
            and target.ref == "refs/heads/trunk"
            and re.fullmatch("[a-f0-9]{64}", self.policy)
            and positive(self.expires)
            and self.scope.project_title.strip()
        ):
            raise ValueError("Invalid public epic grant")


@dataclass(frozen=True)
class PilotDraftIssuer:
    grant: PilotGrant
    exchange: Callable
    consume: Callable[[str, str], bool]
    lookup: Callable[[str], str | None]
    clock: Callable[[], int]
    policy: Callable[[], str]
    published: Callable

    def _active(self):
        now = self.clock()
        return (
            positive(now)
            and now < self.grant.expires
            and self.policy() == self.grant.policy
        )

    def _draft(self):
        return DraftIssuer(
            Host(self.grant.scope, self.exchange, self.consume),
            self.grant.approved,
            self._active,
        )

    @property
    def issuer(self):
        return self._draft().issuer

    def allows(self, intent):
        try:
            return self._draft().allows(intent)
        except (Unavailable, OSError, *INVALID):
            return False

    def dispatch(self, reservation, claim):
        return self._issue(reservation, claim, send=True)

    def observe(self, reservation, claim):
        return DispatchObservation(
            claim=claim.token, result=self._issue(reservation, claim, send=False)
        )

    def _issue(self, reservation, claim, *, send):
        def authorized():
            return (
                self.published(self.grant, reservation, claim) is True
                and self._active()
            )

        try:
            if not self.allows(reservation.intent) or not authorized():
                return IdentityResult(reservation=reservation, status="unsupported")
            scope = self.grant.scope
            _, payload = _payload("draft", scope, reservation, claim)
            path = f"repos/{scope.repository}/issues"
            request = digest(
                [scope.repository_id, scope.project, "POST", path, payload]
            )
            binding = digest(
                [
                    "github.public-draft/v1",
                    asdict(scope),
                    self.grant.approved.model_dump(mode="json"),
                    self.grant.policy,
                    self.grant.expires,
                    reservation.model_dump(mode="json"),
                    claim.token,
                    request,
                ]
            )
            key = "draft:" + reservation.key
            host = _PilotHost(
                scope,
                self.exchange,
                self.consume,
                key,
                request,
                binding,
                payload,
                self.lookup,
                authorized,
            )
            draft = DraftIssuer(host, self.grant.approved, authorized)
            result = (
                draft.dispatch(reservation, claim)
                if send
                else draft.observe(reservation, claim).result
            )
            if result.status == "issued":
                host.check()
                host.require_binding()
            return result
        except (Unavailable, OSError, *INVALID):
            return IdentityResult(
                reservation=reservation, status="uncertain", evidence=("observe-only",)
            )


@dataclass(frozen=True)
class _PilotHost(Host):
    key: str
    request: str
    binding: str
    payload: dict
    lookup: Callable
    authorized: Callable
    listed: list = field(default_factory=list, init=False)

    def _repository_visibility(self, row):
        check(
            positive(row["id"])
            and row["private"] is False
            and row["visibility"] == "public"
        )

    def _project_visibility(self, project):
        return project["public"] is True

    def _call(self, method, path, data=None):
        result = super()._call(method, path, data)
        if path == "user":
            check(positive(result["id"]))
        return result

    def require_binding(self):
        check(self.lookup(self.key) == self.binding and self.authorized())

    def _inventory(self):
        rows = super().read("issues?state=all&per_page=100")
        check(type(rows) is list and len(rows) <= 1)
        return rows

    def _identity(self, row):
        check(
            "pull_request" not in row
            and positive(row["id"])
            and positive(row["number"])
            and type(row["node_id"]) is str
            and row["node_id"].strip()
            and positive(row["user"]["id"])
            and row["user"]["id"] == self.scope.actor_id
            and row["repository_url"]
            == "https://api.github.com/repos/" + self.scope.repository
            and all(row[k] == v for k, v in self.payload.items())
        )
        return row["number"], row["id"], row["node_id"]

    def read(self, suffix):
        if suffix == "issues?state=all&per_page=100":
            self.listed.clear()
            rows = self._inventory()
            if rows:
                self.require_binding()
                self.listed.append(self._identity(rows[0]))
            return rows
        check(self.listed and suffix == f"issues/{self.listed[0][0]}")
        detail = super().read(suffix)
        check(self._identity(detail) == self.listed.pop())
        return detail

    def _effect(self, key, method, path, data, *, conditional=None):
        check(
            key == self.key
            and method == "POST"
            and path == f"repos/{self.scope.repository}/issues"
            and conditional is None
            and digest(
                [self.scope.repository_id, self.scope.project, method, path, data]
            )
            == self.request
        )
        self.check()
        check(not self._inventory() and self.authorized())
        check(self.claim(key, self.binding) is True, "already-claimed")
        self.check()
        check(not self._inventory())
        self.require_binding()
        return self._call(method, path, data)
class Host:
    scope: Scope
    exchange: Callable
    claim: Callable

    def _call(self, method, path, data=None):
        try:
            return self.exchange(method, path, data)
        except Failure as error:
            raise _failure(error) from None
        except (OSError, TimeoutError, ValueError):
            raise Unavailable("unavailable") from None

    def _repository_visibility(self, row):
        check(row["private"] is True, "repository-public")

    def _project_visibility(self, project):
        return project["public"] is False

    def repository(self):
        row = self._call("GET", "repos/" + self.scope.repository)
        check(row["id"] == self.scope.repository_id, "repository-id")
        check(row["full_name"] == self.scope.repository, "repository-name")
        self._repository_visibility(row)
        check(row["archived"] is False, "repository-archived")
        return row

    def read(self, suffix):
        return self._call("GET", f"repos/{self.scope.repository}/{suffix}")

    def query(self, query, **variables):
        result = self._call("POST", "graphql", dict(query=query, variables=variables))
        check(not result.get("errors") and result.get("data"), "graphql-unavailable")
        return result["data"]

    def check(self):
        row = self.repository()
        check(
            self._call("GET", "user")["id"] == self.scope.actor_id
            and row["permissions"]["push"] is True,
            "denied",
        )
        project = self.query(
            CONFIG,
            owner=self.scope.repository.split("/")[0],
            number=self.scope.project_number,
        )["user"]["projectV2"]
        check(
            project
            and project["title"] == self.scope.project_title
            and project["id"] == self.scope.project
            and self._project_visibility(project)
            and project["closed"] is False
            and project["viewerCanUpdate"] is True,
            "project-unavailable",
        )
        check(project["fields"]["pageInfo"]["hasNextPage"] is False, "partial-fields")
        fields = {
            f["name"]: f for f in project["fields"]["nodes"] if f["name"] in FIELDS
        }
        for key, identifier in self.scope.fields:
            check(
                sum(f["name"] == key for f in project["fields"]["nodes"]) == 1
                and fields[key]["id"] == identifier
                and fields[key]["dataType"] == FIELDS[key],
                "field-mismatch-" + key,
Codex agrees M4-R1-F1 needed explicit separation of the launcher fixture from the outer Git check. Appended ancestry and path delta, leaving the original traces unchanged. New SHA256 fdf61be510dc9ab0fa213f77d7e575674a8c91fd4d43accd2cfc537a73de69e9. Owner has since directed replanning for untracked work. This review is solely of the observed hold.
