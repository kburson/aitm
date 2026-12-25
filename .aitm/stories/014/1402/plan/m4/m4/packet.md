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
