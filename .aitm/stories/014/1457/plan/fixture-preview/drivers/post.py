"""Fresh read-only reconstruction of both histories and the external effects."""
import json,sys,sqlite3,subprocess,hashlib
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
from final_snapshot import snapshot,git,tip,life,blob
from read import records,sign
from aitm_core.models.operations import story_event_path
from aitm_core.housekeeping.routes import verify_manifest
from aitm_core.signoff import _close_path,CloseReceipt
from aitm_core.delivery.record import delivery_proof_path,read_delivery_proof
from aitm_core.evidence import CloseEvidence
from aitm_core.machine.completion_guards import evaluate_completion_exit
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.evidence import DeliveryVerified
from aitm_core.signoff import RetroInput
import tomllib
from aitm_github.source import digest

def sha(data):return hashlib.sha256(data).hexdigest()
def code(r):return subprocess.check_output(['git','-C','fixture-remote','rev-parse',r],text=True).strip()
def read():
 t=tip(); db=records(); base='f584ac7648273d4957065697fc459b70c74a8b92'
 first='8620726aa297177c963ebdc5da6d9f9e75466b2d'
 ci=json.loads(Path('ci.json').read_bytes())
 assert code('trunk')==ci['tested']==code('refs/pull/910002/merge')
 assert code('trunk^1')==first and code('trunk^2')==code('fixture-900002')==ci['head']
 assert code('trunk^{tree}')==ci['tree']
 assert code('fixture-900002^')==first
 assert subprocess.check_output(['git','-C','root','rev-parse','records'],text=True).strip()==t
 assert subprocess.check_output(['git','-C','root','status','--porcelain'])==b''
 nodes=(900001,900002)
 snap=snapshot(db)
 assert snap[1:4]==['done','done',33],snap
 refs={}
 for actor in ('900001','900002'):
  n=int(actor)
  stream=story_event_path(n)
  old=blob(base,stream); latest=blob(t,stream)
  assert latest.startswith(old)
  lines=[json.loads(v) for v in latest[len(old):].splitlines()]
  final=[v for v in lines if v['type']=='core.state.changed'][-1]
  assert final['data']['to']['terminal'] and final['data']['to']['state_id']=='done'
  op=final['operation_id']; cl=CloseReceipt.model_validate_json(blob(t,_close_path(n,op)))
  assert cl.story==n and cl.operation==op and cl.workflow==life(t,n).workflow_state
  claim=json.loads(Path(op+'.scope').read_bytes())
  rec=verify_manifest(lambda p:blob(t,p),n,op,cl.housekeeping,claim['workflow'],claim['policy'])
  assert rec['scope']==claim
  assert len(rec['slots'])==14
  config=subprocess.check_output(['git','-C','fixture-remote','show','trunk:aitm-workflow.toml'])
  assert sha(config)==claim['workflow']
  state,=[row for row in tomllib.loads(config.decode())['states'] if row['id']==cl.workflow.state_id]
  assert state['onEnter']==[HOSTED_DELIVERY.terminal_guard,*[key for phase,key in rec['slots'] if phase=='onEnter']]
  assert cl.disposition=='delivered'
  retro=RetroInput(story=n,path=cl.retro,content=blob(t,cl.retro),confidence=cl.confidence,by=cl.author)
  assert retro.digest==cl.retro_digest
  effects=db.execute('select effects.rowid,request,observed from effects join claims using(id) where operation=? order by effects.rowid',(op,)).fetchall()
  assert len(effects)==6
  observed=[json.loads(row[2]) for row in effects]
  assert [x[1] for x in observed[:4]]==['actual','actual-coverage','disposition','cost']
  assert observed[4:]==[['offline-issue-'+actor,'COMPLETED'],['offline-item-'+actor,'98236657']]
  summary=[]
  for row in lines:
   data=row['data']
   summary.append([row['ts'],row['type'],row['id'],data.get('code'),data.get('ok'),data['to']['state_id'] if row['type']=='core.state.changed' else None])
  pending,=[v for v in lines if v['type']=='core.action.pending']
  complete,=[v for v in lines if v['type']=='core.action.completed']
  assert all(pending['data'][key]==complete['data'][key] for key in ('origin_operation','owner','action_id','target_version','owner_version'))
  assert pending['data']['origin_operation']==op and complete['data']['proof_refs']==['projection:verified-readback']
  assert not any(v['type']=='core.action.failed' for v in lines)
  refs[actor]=dict(operation=op,action_projection=dict(pending=pending['id'],completed=complete['id'],proof=complete['data']['proof_refs'],outstanding=0),closeout=sha(blob(t,_close_path(n,op))),manifest=cl.housekeeping,retro=sha(blob(t,str(Path(stream).parent/'retro/rehearsal.md'))),log=sha(latest),events=summary)
  if n==900002:
   proof,=[v for v in lines if v['type']=='core.delivery.verified']
   fact=proof['data']
   path=delivery_proof_path(n,fact['receipt_digest'])
   assert sha(blob(t,path))==fact['receipt_digest'] and fact['result_ref']==ci['tested']
   outcome,=[v for v in lines if v['type']=='core.outcome.recorded' and v['data']['phase']=='close']
   assert {path,'delivery:'+proof['id']}<=set(outcome['data']['proof_refs'])
   retained=read_delivery_proof(blob(t,path),DeliveryVerified.model_validate_json(json.dumps(fact)))
   assert retained and retained.digest==cl.delivery_digest
   check=evaluate_completion_exit(HOSTED_DELIVERY.terminal_guard,CloseEvidence(proof=retained),cl.disposition,retro)
   missing=evaluate_completion_exit(HOSTED_DELIVERY.terminal_guard,CloseEvidence(),cl.disposition,retro)
   assert check.status=='pass' and missing.status=='unavailable'
   refs[actor]['terminal_guard']=dict(guard=HOSTED_DELIVERY.terminal_guard,retained_replay=check.code,omission=missing.code)
  else:
   guard,=[v['data'] for v in lines if v['type']=='core.guard.evaluated' and v['data']['guard']==HOSTED_DELIVERY.terminal_guard and v['data']['operation']==op]
   assert guard['ok'] and guard['code']=='aggregate-required-scope-current'
   refs[actor]['terminal_guard']=guard
 rows=db.execute('select claims.id,fingerprint,operation,actor,request,observed from claims join effects using(id) order by effects.rowid').fetchall()
 assert sha(json.dumps(rows[:12]).encode())=='e275b9cccc0aecff3dce5c333f5843f568fda16ef764a376b0ccc9dfa8e09a98'
 assert all(v[3]==802 for v in rows[12:])
 dispatch=[json.loads(x) for x in Path('dispatch.jsonl').read_text().splitlines()]
 assert len(dispatch)==16
 assert len({v['key'] for v in dispatch})==len(dispatch)
 expected=[]
 commits=git('rev-list','--reverse',base+'..'+t).decode().splitlines()
 paths=set()
 transitions={}
 for commit in commits:
  diff=git('diff-tree','--no-commit-id','-r','--name-only',commit).decode().splitlines()
  assert diff and all(x.startswith(('.aitm/operations/','.aitm/stories/9000/900001/','.aitm/stories/9000/900002/')) for x in diff),diff
  paths.update(diff)
  for path in diff:
   if '/housekeeping/effects/' in path:
    data=json.loads(blob(commit,path))
    transitions.setdefault(path,[]).append(dict(commit=commit,operation=data['operation'],target=data['delta']['target'],prior=data['delta']['prior'],desired=data['delta']['desired'],state=data.get('state','proposed'),observation=data.get('observation')))
 assert len(transitions)==8
 for rows_of_one in transitions.values():
  assert [x['state'] for x in rows_of_one]==['proposed','claimed','confirmed']
  assert len({x['operation'] for x in rows_of_one})==1
  assert rows_of_one[-1]['desired']==rows_of_one[-1]['observation']['value']
 for i,row in enumerate(rows[12:],13):
  k,pin,op,actor,request,value=row
  data=json.loads(value)
  if op.startswith('stage-'):assert op[6:] in commits
  else:
   claim,=[v for v in dispatch if v['key']==k]
   assert [claim[j] for j in ('fingerprint','operation','actor','request','result')]==[pin,op,actor,request,data]
   assert claim['at']<claim['expiry']
  expected.append(dict(index=i,key=k,fingerprint=pin,operation=op,actor=actor,request=request,result=data))
 assert len(expected)==21 and sum(x['operation'].startswith('stage-') for x in expected)==5
 assert max(x['index'] for x in expected if x['operation']==refs['900002']['operation'])<min(x['index'] for x in expected if x['operation']==refs['900001']['operation'])
 assert t==tip() and snap==snapshot(records())
 return dict(snapshot=snap,base=base,projection_mutations=transitions,code=ci,subjects=refs,effects=expected,commits=commits,paths=sorted(paths))
if __name__=='__main__':
 doc=read()
 pin=digest([doc,sys.argv[1]])
 print(json.dumps([doc,sign('read',pin)]))
