"""Read only. Independent, fresh check after local terminal publication."""
import sys,os,json,hashlib
from pathlib import Path
from dataclasses import asdict
sys.path.append(str(Path(__file__).parent))
import project_operator as a
from snapshot import life,tip,blob
from final_snapshot import snapshot
from native_facts import terminal,events,child
from aitm_core.housekeeping.model import Scope
from aitm_core.housekeeping.routes import verify_manifest
from aitm_core.signoff import _close_path,CloseReceipt
from aitm_github.configured_close import Close
os.chdir(a.folder)
n=int(sys.argv[2])
t=tip(); f=life(t,n)
assert f.workflow_state.terminal
op=[e.operation_id for e in events(t,n) if e.type=='core.state.changed'][-1]
cl=CloseReceipt.model_validate_json(blob(t,_close_path(n,op)))
assert cl.story==n and cl.workflow==f.workflow_state and cl.operation==op
manifest=verify_manifest(lambda p:blob(t,p),n,op,cl.housekeeping,a.d.workflow,a.d.policy)
assert len(manifest['slots'])==14
s=Scope(**manifest['scope'])
assert s.mode=='hosted' and s.outcome=='delivered'
route,board=a.initialize(n,op)
route.check()
db=a.db
assert snapshot(db)[0]==t
class Bound:
 def authorized(self,scope,operation):return (scope,operation)==(s,op) and tip()==t
close=Close(board,s,Bound(),a.status['In review'],a.status['Done'])
assert close.confirmed(s,op) and close.probe(s,op)
terminal(db,asdict(a.d),t,s,op,True)
if n==900001:child(asdict(a.d),t,db)
values={}
for row in manifest['results']:
 for delta in row['comparisons']:
  target=delta['target']
  k=target['field']
  if k not in ('actual','actual-coverage','disposition','cost','size','linked-pr','blocked','estimate'):continue
  ob=board.observe(s.item,k)
  assert ob.complete and ob.version
  expect=delta['desired'][0] if k=='estimate' else delta['desired']
  assert json.loads(json.dumps(ob.value))==expect
  values[k]=ob.value
  if k in ('actual','actual-coverage','disposition','cost'):
   route.receipt(close.key(k),'POST','graphql',board.mutation(s.item,k,ob.value),[s.item,k,ob.value])
assert len(values)==8 and values['linked-pr']==(910002,) and values['blocked']==()
rows=db.execute('select operation,observed from claims join effects using(id) where operation=? order by effects.rowid',(op,)).fetchall()
assert len(rows)==6
assert t==tip()
summary=dict(tip=t,scope=asdict(s),operation=op,closed=True,done=True,housekeeping=cl.housekeeping,checks=[x['decision'] for x in manifest['results']],values=values,observations=[json.loads(v) for _,v in rows],ledger=snapshot(db))
print(json.dumps(summary,sort_keys=True,indent=2))
