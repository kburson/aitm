"""Consume exactly one queued terminal projection audit, checked by installed ActionRunner."""
import sys,datetime,json,time,os,subprocess
from pathlib import Path
from dataclasses import asdict
sys.path.append(str(Path(__file__).parent))
import project_operator as a
from aitm_core.cli.app import build_cli
from aitm_core.housekeeping.model import Scope,Target,Observation
from aitm_core.housekeeping.drift import Decision
from aitm_core.housekeeping.routes import verify_manifest
from aitm_core.signoff import _close_path,CloseReceipt
from aitm_github.configured_close import Close
from aitm_github.adoption import authorized_session
from snapshot import blob,life
def tip():return subprocess.check_output(["git","-C",a.folder/"fixture-planning","rev-parse","records"],text=True).strip()
from native_facts import events
from typer.testing import CliRunner
n=int(sys.argv[2])
os.chdir(a.folder)
t=tip()
assert t==a.anchor.repository.tip().revision
f=life(t,n)
assert f.workflow_state.terminal
pending,=[e for e in events(t,n) if e.type=='core.action.pending']
p=pending.data
op=p['origin_operation']
route,board=a.initialize(n,op)
cl=CloseReceipt.model_validate_json(blob(t,_close_path(n,op)))
assert cl.story==n and cl.operation==op and cl.workflow==f.workflow_state
manifest=verify_manifest(lambda key:blob(t,key),n,op,cl.housekeeping,a.d.workflow,a.d.policy)
s=Scope(**manifest['scope'])
assert len(manifest['slots'])==14
initial=list(a.db.iterdump())
def val(x):return tuple(val(y) for y in x) if type(x)==list else x
def fresh():
 assert t==tip()
 return route.read(('terminal-audit',t,n,op,cl.housekeeping))==[t,n,op,cl.housekeeping]
class Native:
 def authorized(self,scope,operation):
  return (scope,operation)==(s,op) and tip()==t
 def drift_decisions(self,scope):
  assert scope==s
  fields={'status':a.status['Done']}
  for row in manifest['results']:
   for delta in row['comparisons']:
    key=delta['target']['field']
    if key not in ('actual','actual-coverage','disposition','cost','size','estimate','linked-pr','blocked'):continue
    desired=val(delta['desired'])
    value=desired[0] if key=='estimate' else desired
    assert key not in fields or fields[key]==value
    fields[key]=value
  assert len(fields)==9
  for key,value in fields.items():
   live=board.observe(s.item,key)
   accepted=Observation(value,cl.housekeeping)
   decision=Decision(s,Target(s.repo,n,key),accepted,accepted,live,str(a.d.reader),t,op,datetime.datetime.now(datetime.UTC).isoformat())
   print('fresh signed audit',key,decision.classify(),file=sys.__stdout__,flush=True)
   yield decision
host=Close(board,s,Native(),a.status['In review'],a.status['Done'])
class Session:
 def __init__(self):self.expires=time.time()+500
 def authenticated(self):return time.time()<self.expires and t==tip()
 def matches(self,i,policy):return i.store==a.anchor.store and policy.source==a.policy.source
 def published(self,story):
  assert story==n and fresh() and host.confirmed(s,op)
  return op,host
 def verify_publication(self,scope,operation):
  return (scope,operation)==(s,op) and fresh() and host.confirmed(s,op)
assert fresh() and host.confirmed(s,op)
flags=[str(n),op,p['owner'],p['action_id'],str(p['target_version']),p['owner_version']]
print('before',t,*flags,flush=True)
os.chdir(a.folder/'root')
with authorized_session(Session()):
 result=CliRunner().invoke(build_cli(),['--json','actions','retry',*flags])
 if not result.stdout:raise AssertionError(result.output) from result.exception
 outcome=json.loads(result.stdout)
 outcome=outcome.get('result',outcome)
 print(json.dumps(outcome),flush=True)
 assert outcome['local']=='completed' and outcome['publication']=='verified'
os.chdir(a.folder)
after=tip()
assert list(a.db.iterdump())==initial and after==a.anchor.repository.tip().revision
proof,=[e for e in events(after,n) if e.type=='core.action.completed']
assert proof.data['origin_operation']==op and 'projection:verified-readback' in proof.data['proof_refs']
assert (after==t)==(sys.argv[3]=='again')
print('verified terminal audit, unchanged provider',n,op,after)
