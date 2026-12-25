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
