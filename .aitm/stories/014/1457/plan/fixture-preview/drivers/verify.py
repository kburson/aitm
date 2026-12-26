"""Verify the fixture only. Core executes the real sandbox and policy test."""
import sys,os,subprocess,json,hashlib
from pathlib import Path
def audit(name,args):
 if name.startswith('socket.'):raise RuntimeError('no network')
sys.addaudithook(audit)
from aitm_core.cli.app import build_cli
from aitm_core.models.binding import StoryRef
from aitm_core.setup.init import _active_installation
from aitm_core.services import preflight_policy,ServicePorts
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path
from aitm_core.verification.receipts import VerificationReceipt,read_retained_capture
from aitm_core.verification.capture import CaptureManifest,manifest_applicable
from aitm_core.verification.guards import latest_managed_pre_push,current_attempt,LocalCandidateProof,VerificationBasis,HostedCandidate,CandidateVerification,SourceSnapshot
from aitm_core.managed.lifecycle_runtime import ManagedLifecycleAccess, HostedPhaseInvocation, HostedPhaseRequest
from aitm_github.adoption import authorized_session
from typer.testing import CliRunner
import time,secrets
l=Path(sys.argv[1]).resolve()
z=Path(__file__).resolve().parent
d=l.parent
os.chdir(l/'root')
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
def rev(ref):return git('rev-parse',ref)
def remote():return git('-C',l/'fixture-planning','rev-parse','records')
assert os.getenv('GIT_ALLOW_PROTOCOL')=='file' and not os.getenv('GH_TOKEN')
for r in ['fixture-remote','fixture-planning']:assert git('remote','get-url',r)==str(l/r)
n=int(sys.argv[2])
phase=sys.argv[3]
def sha(b):return hashlib.sha256(b).hexdigest()
anchor,_=_active_installation(Repository(Path.cwd(),'refs/heads/records'))
repo=anchor.repository
policy=preflight_policy(anchor).policy
assert policy and policy.workflow.digest=='023b0d682944f055269b7fda848ee6133917b364400fada44038a2aceab400e9'
assert sha(Path('aitm.user.toml').read_bytes())=='24556dead18d3fcc38e6d8248a36669af07e85759c0f6ef1aa61d8741cfd3139'
lease=Workspace(anchor).lookup(StoryRef(story=n))
assert lease.active and lease.session=='Codex-1457'
flags=('--binding',lease.identity,'--generation',lease.generation,'--session',lease.session)
def at(n,tip=None):
 path=story_event_path(n)
 r=repo.tip() if tip is None else tip
 return fold(repo.read_blobs(r.tree,(path,))[path].splitlines(keepends=True),core_reducers())
def state():return at(n).domains['lifecycle'].workflow_state.state_id
def call(*args):
 print('before',args[0],state(),remote(),flush=True)
 out=CliRunner().invoke(build_cli(),['--json',*map(str,args)])
 if not out.stdout:raise AssertionError(out.output) from out.exception
 r=json.loads(out.stdout);r=r.get('result',r)
 print('outcome',r['local'],r.get('publication'),state(),repo.tip().revision,remote(),flush=True)
 (d/(phase+'-raw.json')).write_text(json.dumps(r,indent=2))
 if r['local']!='completed' or r.get('publication')=='pending':
  print(json.dumps(r),flush=True)
  sys.exit(2)
 return r
def snap(ref):
 return SourceSnapshot(commit=rev(ref),tree=rev(ref+'^{tree}'))
base='8620726aa297177c963ebdc5da6d9f9e75466b2d'
branch='refs/heads/fixture-900002'
target='refs/heads/trunk'
head=snap(branch)
assert git('merge-base',head.commit,base)==base and head.commit!=base
def execution(snapshot):
 active=current_attempt(at(900002,snapshot))
 assert active and (active.binding,active.generation)==(lease.identity,lease.generation)
 run=latest_managed_pre_push(active)
 assert run and run.phase=='finished' and run.outcome=='passed' and run.proof and run.candidate.source==head
 raw=read_retained_capture(repo,run,story=900002,policy=policy.source.digest)
 assert raw and manifest_applicable(anchor,lease,policy,CaptureManifest.model_validate_json(raw))
 return run
def signed(kind,data=None):
 req=[kind,data,secrets.token_hex(16)]
 proof,sig=json.loads(subprocess.check_output([sys.executable,'-IB',z/'witness.py'],cwd=l,input=json.dumps(req).encode()))
 (l/'seen.sig').write_text(sig+'\n')
 subprocess.run(['ssh-keygen','-Y','verify','-q','-n','configured-test','-f','allowed','-I','read','-s','seen.sig'],input=proof.encode(),cwd=l,check=True)
 request,facts,ts=json.loads(proof)
 assert request==req and abs(time.time()-ts)<60 and facts['tip']==remote()
 assert facts['head']==head.commit and facts['tree']==head.tree
 print('signed',kind,facts['tip'],facts['head'],file=sys.__stdout__,flush=True)
 return facts
class Session:
 def __init__(self):
  self.expiry=time.time()+480
  self.info=signed(phase,n)
 def authenticated(self):return time.time()<self.expiry and self.info['tip']==remote()
 def matches(self,i,p):return i.store==anchor.store and p.source==policy.source and p.workflow.digest==policy.workflow.digest and p.revision==policy.revision
 def phase(self,req):
  assert req==HostedPhaseRequest(phase,n,lease.identity,lease.generation,lease.session)
  access=ManagedLifecycleAccess(anchor,n,lease.session,phase,binding=lease.identity,generation=lease.generation)
  ports=ServicePorts() if phase=='test' else candidate_ports()
  return HostedPhaseInvocation(access,ports)
 def observe_ordinary_merge(self,request):
  from aitm_core.delivery.observe import DeliveryObservation
  from aitm_core.delivery.remote import OrdinaryMergeReceipt
  assert phase=='deliver' and request.binding==lease.identity and request.generation==lease.generation and request.session==lease.session
  assert request.inputs.review.review_id=='fixture-XPR-1457' and request.inputs.review.reviewed.head==head.commit and request.inputs.review.reviewed.tree==head.tree
  facts=signed('merge-read',request.operation_id)
  assert facts['tip']==request.planning and request.inputs.previous_target==base and request.inputs.target.ref==target
  refs=tuple('fixture-'+key+':'+facts[key] for key in ['merge','review','ci'])
  return OrdinaryMergeReceipt(operation_id=request.operation_id,observation=DeliveryObservation(target=request.inputs.target,previous=base,result=facts['tested'],method='merge',authority=anchor.code_remote,proof_refs=refs))
def candidate_ports():
 def hosted():
  facts=signed('candidate',n)
  return HostedCandidate(anchor.code_repository,facts['number'],target,base,head,SourceSnapshot(commit=facts['tested'],tree=head.tree))
 def basis(call):
  run=execution(call.snapshot)
  return VerificationBasis(n,lease.attempt,lease.generation,run.candidate,policy.source.digest,'story-tagged',not at(n,call.snapshot).domains['lifecycle'].relationships.children,hosted())
 def local(current):
  run=execution(repo.tip())
  if current.candidate!=run.candidate:return None
  return LocalCandidateProof(n,lease.attempt,lease.generation,run.candidate,policy.source.digest,run.outcome)
 def observe(expected):
  actual=hosted()
  if actual!=expected:return None
  return actual,'passed'
 return ServicePorts(candidate_verification=CandidateVerification(basis,local,observe))
def main():
 if phase=='prepare':
  call('test','prepare',n,*flags,'--offline')
 elif phase=='test':
  with authorized_session(Session()):
   r=call('test',n,*flags)
  path,=[Path(json.loads(v)['receipt']) for v in r['evidence'] if v.startswith('{"receipt":')]
  receipt=VerificationReceipt.model_validate_json(path.read_bytes())
  assert receipt.result=='passed' and receipt.source==head
  assert execution(repo.tip()).proof==receipt.proof
  for k in ['stdout','stderr']:
   raw=path.with_name(k+'.log').read_bytes()
   assert sha(raw)==getattr(receipt,k+'_sha256')
   (d/'evidence'/('test-'+k+'.log')).write_bytes(raw)
  print(receipt.proof)
  (d/'evidence'/'test.json').write_text(receipt.model_dump_json(by_alias=True,indent=2)+'\n')
 elif phase in ('promote','review.pass','deliver'):
  with authorized_session(Session()):
   if phase=='promote':
    call('promote',n,*flags,'--target','review')
    assert state()=='review'
   elif phase=='review.pass':
    call('review','pass','--story',n,*flags,'--evidence',l/'review/record.json','--identity-map',l/'review/identities.json')
   else:
    call('deliver','--story',n,*flags,'--merge-base',base,'--method','merge','--review','fixture-XPR-1457')
    assert state()=='review'
   assert repo.tip().revision==remote()
 else:raise ValueError(phase)
if __name__=='__main__':main()
