"""Run installed signoff from the exact current authenticated synthetic session."""
import sys,json,datetime,time,subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from dataclasses import asdict
sys.path.append(str(Path(__file__).parent))
import verify as v
import project_operator as a
from aitm_core.signoff import _identity,RetroInput
from aitm_core.cli.evidence import SigningAgent
from aitm_core.metrics.intervals import epoch_ms
from aitm_core.housekeeping.operations import digest
from aitm_core.housekeeping.model import Scope,Observation
from aitm_core.housekeeping.hosted import Receipt
from aitm_core.aggregation import CURRENT
from aitm_github.configured_close import Close
n=v.n
assert n in (900001,900002) and v.phase=='signoff'
life=v.at(n).domains['lifecycle']
attempt=v.current_attempt(v.at(n))
assert bool(attempt)==(n==900002)
assert life.workflow_state.state_id=='review'
t=v.remote()
path=v.story_event_path(n)
log=[json.loads(line) for line in v.git('-C',v.l/'fixture-planning','show',t+':'+path).splitlines()]
cycle=str(log[0]['sequence'])
identity=v.lease.session
assert identity=='Codex-1457'
rel=str(Path(path).parent/'retro'/'rehearsal.md')
file=Path(rel); file.parent.mkdir(parents=True,exist_ok=True)
ci=json.loads((v.l/'ci.json').read_bytes())
if not file.exists():
 subject='Child' if n==900002 else 'Parent with its one delivered child'
 proof='Installed test capture and direct source review' if n==900002 else 'Verified child closeout and current aggregate delivery'
 file.write_text(f"""# {subject} in the isolated Blocked-By rehearsal

Date: {datetime.datetime.now(datetime.UTC).date()}
Cycle: {cycle}
Outcome: delivered
Evidence: {proof} for synthetic 910002 at {ci['tested']}. All 19 checks passed in the isolated candidate export.
Gaps: File Git and simulated provider only. Timing covers the inclusive Dev window. Cost covers reported direct Grok review charges only. Author usage and billed amounts are unknown.
Lessons: Keep the real capture and preserve interrupted writes for independent reconciliation. Prewarm the empty offline environment before prepare.
""")
retro=RetroInput(story=n,path=rel,content=file.read_bytes(),confidence=4,by=SigningAgent(kind='agent',harness='aitm-cli',session=identity))
op=_identity(NS(attempt=attempt,binding=v.lease),retro)
route,board=a.initialize(n,op)
def timestamp(l):return epoch_ms(datetime.datetime.fromisoformat(l['ts']))
start,=[timestamp(l) for l in log if l['type']=='core.state.changed' and l['data']['to']['state_id']=='dev']
frozen=v.l/(op+'.scope')
if n==900002:
 cutoff,=[timestamp(l) for l in log if l['type']=='core.delivery.verified']
 revision=ci['tested']
else:
 cutoff=json.loads(frozen.read_bytes())['cutoff'] if frozen.exists() else int(time.time()*1000)
 revision=digest((('aggregate:'+CURRENT,),retro.digest))
s=Scope(a.d.installation,a.d.repository,n,a.d.project,a.item,cycle,v.lease.generation,revision,digest([900001,900002]),a.d.policy,a.d.workflow,retro.digest,start,cutoff,'delivered','hosted',life.kind)
if not frozen.exists():frozen.write_text(json.dumps(asdict(s),sort_keys=True))
assert json.loads(frozen.read_bytes())==asdict(s)
def immutable(row):
 if type(row)==list:return tuple(immutable(x) for x in row)
 if type(row)==dict:return {k:immutable(x) for k,x in row.items()}
 return row
def signed_snapshot():
 return immutable(route.read(('native',asdict(s))))
facts=signed_snapshot()
print('verified native subject',n,op,digest(facts),asdict(s),flush=True)
class Native:
 def authorized(self,scope,operation):
  return (scope,operation)==(s,op) and file.read_bytes()==retro.content
 def resolve(self,request):
  assert request.operation==op and request.retro==retro and request.outcome=='delivered' and request.generation==s.generation
  assert request.life.story_id==n and request.policy==s.policy
  assert len(request.slots)==14
  self.request=request
  assert signed_snapshot()==facts
  return s
 def read(self,request,name):
  assert request is self.request
  if name=='exceptions':return None
  value=facts[0][name]
  return Receipt(s,op,name,value,digest((asdict(s),op,name,value)))
 def authenticate(self,receipt):
  return self.read(self.request,receipt.field)==receipt
 def observe(self,scope,target):
  assert scope==s and target.story==n and target.authority==s.repo
  if target.field=='signoff':return self.request.approval()
  current=signed_snapshot()
  value=current[1][target.field]
  return Observation(value,digest((asdict(s),target.field,value)))
 def drift_decisions(self,scope):return ()
host=Close(board,s,Native(),a.status['In review'],a.status['Done'])
for name in ('actual','actual-coverage','disposition','cost','issue','status'):
 a.allowed_keys[route.claim_key(host.key(name))]=name
class TerminalSession(v.Session):
 def __init__(self):
  super().__init__()
  self.latest=t
  self.expiry=time.time()+900
 def authenticated(self):
  if time.time()>self.expiry:return False
  tip=v.remote()
  if tip!=self.latest:
   old=self.latest
   assert v.git('merge-base',old,tip)==old
   names=v.git('diff','--name-only',old,tip).splitlines()
   prefix=str(Path(path).parent/'evidence'/'housekeeping')+'/'
   assert names and all(k.startswith((prefix,'.aitm/operations/')) for k in names),names
   self.latest=tip
  return True
 def phase(self,req):
  assert self.handoff(req)
  access=v.ManagedLifecycleAccess(v.anchor,n,identity,v.phase,binding=v.lease.identity,generation=v.lease.generation)
  return v.HostedPhaseInvocation(access,v.ServicePorts())
 def handoff(self,req):
  return req==v.HostedPhaseRequest(v.phase,n,v.lease.identity,v.lease.generation,identity)
 def coordinator(self,req):
  assert self.handoff(req)
  return host
if len(sys.argv)>4 and sys.argv[4]=='inspect':
 from missing import controls
 controls(v,a,t,n,op,s,facts,host.native,retro)
 print('signed facts',json.dumps(facts))
 sys.exit(0)
with v.authorized_session(TerminalSession()):
 r=v.call('signoff',n,*v.flags,'--retro',rel,'--confidence',4)
 assert v.state()=='done' and v.repo.tip().revision==v.remote()
 assert host.confirmed(s,op)
 print('confirmed independently after publication',op,v.remote())
