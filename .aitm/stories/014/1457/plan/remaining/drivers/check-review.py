"""Only use installed entry points on the network-denied copy."""
import sys,os,subprocess,json,hashlib
from pathlib import Path
from aitm_core.cli.app import build_cli
from aitm_core.models.binding import Binding,StoryRef
from aitm_core.setup.init import _active_installation
from aitm_core.services import preflight_policy
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path
from aitm_core.setup.journal import state_directory
from typer.testing import CliRunner
tmp=Path(sys.argv[1])
os.chdir(tmp/'root')
anchor,_=_active_installation(Repository(Path.cwd(),'refs/heads/records'))
repo=anchor.repository
policy=preflight_policy(anchor).policy
n=int(sys.argv[2])
def remote():
 return subprocess.check_output(["git","-C",tmp/"fixture-planning","rev-parse","records"],text=True).strip()
def life():
 path=story_event_path(n)
 return fold(repo.read_blobs(repo.tip().tree,(path,))[path].splitlines(keepends=True),core_reducers()).domains['lifecycle']
def current():return life().workflow_state.state_id
assert hashlib.sha256(Path('aitm-workflow.toml').read_bytes()).hexdigest()=='023b0d682944f055269b7fda848ee6133917b364400fada44038a2aceab400e9'
def call(*args):
 print('before',n,current(),remote(),args[0],flush=True)
 out=CliRunner().invoke(build_cli(),['--json',*map(str,args)])
 if not out.stdout:raise AssertionError(out.output) from out.exception
 r=json.loads(out.stdout);r=r.get('result',r)
 print('outcome',r['local'],r.get('publication'),current(),repo.tip().revision,remote(),flush=True)
 if r['local']!='completed':
  print(json.dumps(r),flush=True)
  sys.exit(2)
 return r
paths={role:f'.aitm/stories/9000/{n}/{role}/current.md' for role in ('design','plan')}
lease=Workspace(anchor).lookup(StoryRef(story=n))
assert current()=='dev' and n==900002
plan=life().accepted_documents["plan"]
assert hashlib.sha256(repo.read_blobs(repo.tip().tree,(plan.path,))[plan.path]).hexdigest()=='e91afb45452f0c3ea20119753dfca40c59d1341fad5dbb65b1dfd80df7029988'
def coords(l):
 return ('--binding',l.identity,'--generation',l.generation,'--session',l.session)
att='offline-1457-1'
branch='refs/heads/fixture-900002'
source='8620726aa297177c963ebdc5da6d9f9e75466b2d'
tree='912c695cff46be025030f2709c26340e53cd5d58'
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
assert git('rev-parse','trunk')==source and git('rev-parse',source+'^{tree}')==tree
grantpath=f'.aitm/stories/9000/{n}/attachments/pickup.json'
if lease.active and lease.purpose=='planning':
 call('unbind',n,*coords(lease),'--path',plan.path)
 lease=Workspace(anchor).lookup(StoryRef(story=n))
if not lease.active:
 call('bind',n,'--implementation','--attempt',att,'--session','Codex-1457','--session-namespace','story-900002','--session-provider','openai','--branch',branch,'--branch-mode','create','--commit',source,'--tree',tree,'--path',plan.path,'--path',grantpath)
 lease=Workspace(anchor).lookup(StoryRef(story=n))
assert lease.active and lease.purpose=='implementation' and lease.branch==branch and lease.attempt==att
print("implementation",lease.generation,lease.branch,lease.attempt,git('rev-parse',branch),flush=True)
flags=coords(lease)
from aitm_github.pickup import Grant,Receipt
from aitm_core.cli.managed_catalog import PickupArguments
from aitm_github.adoption import authorized_session
import time,secrets
draft=tmp/'fixture-draft.json'
args=PickupArguments(story=n,session=lease.session,binding=lease.identity,generation=lease.generation,target='dev')
if sys.argv[3]=='attach':
 assert life().jit.outcome=='accepted' and not draft.exists()
 draft.write_text(json.dumps(dict(synthetic=True,number=910002,story=n,branch=branch,source=source,base=source,target=life().delivery_target.ref,store=anchor.store.store_uuid,status='draft'),sort_keys=True))
 proof='fixture-draft:'+hashlib.sha256(draft.read_bytes()).hexdigest()
 g=Grant(request=args,installation=anchor.store.store_uuid,remote=anchor.code_remote,revision=policy.revision,policy=policy.source.digest,workflow=policy.workflow.digest,attempt=att,branch=branch,source=lease.source,target=life().delivery_target,base=source,number=910002,draft=True,proof_refs=(proof,))
 assert g.read.path==grantpath
 f=Path(grantpath);f.parent.mkdir(exist_ok=True,parents=True)
 assert not f.exists()
 f.write_text(g.model_dump_json())
 call('sync',n,*flags,'--path',grantpath)
 assert repo.read_blobs(repo.tip().tree,(grantpath,))[grantpath]==f.read_bytes() and remote()==repo.tip().revision
 print('synthetic external draft input',proof,g.read.digest)
 sys.exit(0)
trace=[]
def signed(pin):
 req=[pin,secrets.token_hex(16)]
 proof,sig=json.loads(subprocess.check_output([sys.executable,'-IB',Path(__file__).with_name('review-observer.py')],cwd=tmp,input=json.dumps(req).encode()))
 (tmp/'seen.sig').write_text(sig+'\n')
 subprocess.run(['ssh-keygen','-Y','verify','-q','-n','configured-test','-f','allowed','-I','read','-s','seen.sig'],input=proof.encode(),cwd=tmp,check=True)
 request,raw,tip,ledger,ts=json.loads(proof)
 assert request==req and tip==remote() and abs(time.time()-ts)<60
 trace.append([pin,tip,ledger])
 return Grant.model_validate_json(json.dumps(raw))
class Session:
 def authenticated(self):return time.time()<expiry and signed_grant.request==args
 def matches(self,i,p):return i.store==anchor.store and p.source==policy.source and p.workflow.digest==policy.workflow.digest and p.revision==policy.revision
 def pickup_grant(self,request):
  assert request==args
  return signed_grant
 def observe_pickup(self,request):
  g=signed(request.intent.digest)
  assert g==request.grant==signed_grant
  return Receipt(grant=g,intent_digest=request.intent.digest)
from aitm_core.managed.lifecycle_runtime import ManagedLifecycleAccess, HostedPhaseInvocation,HostedPhaseRequest
from aitm_core.services import ServicePorts
from aitm_core.verification.guards import CandidateVerification,VerificationBasis,ExecutionCandidate,SourceSnapshot,current_attempt
before=remote()
signed_grant=signed('review-'+lease.identity)
assert signed_grant.request==args and lease.active and lease.purpose=='implementation'
expiry=time.time()+300
def basis(call):
 state=fold(call.blobs[story_event_path(n)].splitlines(keepends=True),core_reducers())
 active=current_attempt(state)
 assert active and not active.closed and active.started.attempt==att and active.generation==lease.generation
 head=git('rev-parse',branch)
 assert head==git('rev-parse','trunk')==source
 assert not active.executions
 print('basis',n,att,lease.generation,'head equals baseline',head,'no execution records',file=sys.__stdout__,flush=True)
 return VerificationBasis(n,att,lease.generation,ExecutionCandidate(source=SourceSnapshot(commit=head,tree=git('rev-parse',head+'^{tree}'))),policy.source.digest,None,not life().relationships.children)
class ReviewSession(Session):
 def phase(self,req):
  assert req==HostedPhaseRequest('promote',n,lease.identity,lease.generation,lease.session)
  access=ManagedLifecycleAccess(anchor,n,lease.session,'promote',binding=lease.identity,generation=lease.generation)
  return HostedPhaseInvocation(access,ServicePorts(candidate_verification=CandidateVerification(basis,lambda _:None,lambda _:None)))
with authorized_session(ReviewSession()):
 try:call('promote',n,*flags,'--target','review')
 except SystemExit as ex:
  assert ex.code==2 and remote()==before==repo.tip().revision and current()=='dev'
 else:raise AssertionError
print('signed',trace)
