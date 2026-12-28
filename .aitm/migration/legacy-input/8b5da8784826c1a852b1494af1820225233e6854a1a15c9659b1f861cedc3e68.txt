"""Fresh signed native evidence from the disconnected application and provider files."""
import json,hashlib,datetime,subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from decimal import Decimal
from dataclasses import asdict
from snapshot import life,tip,blob
from terminal_read import pr
from read import records
from aitm_core.metrics.intervals import epoch_ms
from aitm_core.housekeeping import basis,operations
from aitm_core.housekeeping.routes import verify_manifest
from aitm_core.housekeeping.model import Scope,Target
from aitm_core.delivery.record import delivery_proof_path,read_delivery_proof
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import DeliveryVerified
from aitm_core.models.operations import story_event_path
from aitm_core.signoff import _close_path,CloseReceipt
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def events(t,n):return [validate_envelope(l) for l in blob(t,story_event_path(n)).splitlines(keepends=True)]
def ms(ev):return epoch_ms(datetime.datetime.fromisoformat(ev.ts))
def effects(db,d,n):
 item='offline-item-'+str(n)
 facts={i:json.loads(v) for i,v in db.execute('select field,data from facts where item=?',(item,))}
 return {f['key']:facts.get(f['id']) for f in d['fields']}
def terminal(db,d,t,s,op,closed):
 n=s.story
 f=effects(db,d,n)
 assert f['size']['name']=='S' and f['estimate']['number']==3.5
 assert f['status']['name']==('Done' if closed else 'In review')
 assert f['blocked'] is None and pr(d,n)['number']==910002
 if closed:assert db.execute('select state from issues where number=?',(n,)).fetchone()==('CLOSED',)
 for k in ['actual','actual-coverage','disposition','cost']:
  path=operations.effect_path(s,Target(s.repo,n,k))
  effect=json.loads(blob(t,path))
  assert effect['state']=='confirmed' and effect['operation']==op and effect['scope']==asdict(s)
  ob=f[k]
  key='text' if k=='actual-coverage' else 'number'
  actual=ob['issueFieldValue']['optionId'] if k=='disposition' else ob[key]
  assert actual==effect['delta']['desired']==effect['observation']['value']
def child(d,t,db):
 n=900002
 c=life(t,n)
 assert c.workflow_state.terminal and not c.relationships.children and c.relationships.parent==900001
 op=[e.operation_id for e in events(t,n) if e.type=='core.state.changed'][-1]
 receipt=CloseReceipt.model_validate_json(blob(t,_close_path(n,op)))
 assert receipt.operation==op and receipt.story==n and receipt.workflow==c.workflow_state
 rec=verify_manifest(lambda p:blob(t,p),n,op,receipt.housekeeping,d['workflow'],d['policy'])
 scope=Scope(**rec['scope'])
 assert scope.mode=='hosted' and scope.outcome=='delivered'
 terminal(db,d,t,scope,op,True)
 checks=tuple(slot[1] for slot in rec['slots'])
 assert len(checks)==14
 confirmed=tuple(x['decision']['code'] for x in rec['results'])
 return ((n,op,d['policy'],checks,()),),((n,op,d['policy'],True,confirmed),)
def usage(n,cutoff):
 rows=[]
 receipts=[]
 folder=Path('..')/'reviews'
 groups=['source'] if n==900002 else ['design','plan','preparation']
 for group in groups:
  files=sorted((folder/group).glob('run-*.json'))
  assert files
  for file in files:
   row=load(file);u=row['usage']
   assert (row['subtype']=='success' or (group=='source' and row['stopReason']=='max_turn_requests')) and row['requested_model']=='grok-4.7' and row['requested_effort']=='high'
   ident=file.stem.split('-')[-1]
   for role,key in [('request','request_sha256'),('reviewer-response','response_sha256')]:
    assert sha(file.with_name(role+'-'+ident+'.md').read_bytes())==row[key]
   billed=Decimal(str(row['total_cost_usd']))*10**8
   assert int(billed)==billed and billed>0
   amount=int(billed)
   receipts.append((sha(file.read_bytes()),n,'reported','USD',cutoff,amount,((n,amount),)))
   rows.append(('Grok 4.7 High '+group+' round '+ident,str(n),u['cacheReadTokens'],u['inputTokens'],u['outputTokens'],'Reported USD XPR only',cutoff))
 return tuple(sorted(rows)),tuple(receipts)
def answer(d,op,r):
 t=tip()
 db=records()
 if r[0]=='terminal-ready':
  _,data,node,prev,done=r
  s=Scope(**data)
  assert s.cycle==str(events(t,s.story)[0].sequence) and s.repo==d['repository'] and s.item=='offline-item-'+str(s.story)
  assert node=='offline-issue-'+str(s.story)
  terminal(db,d,t,s,op,False)
  return tip()==t
 _,data=r
 s=Scope(**data)
 n=s.story
 assert s.cycle==str(events(t,s.story)[0].sequence) and s.repo==d['repository'] and s.installation==d['installation']
 assert s.item=='offline-item-'+str(n) and s.project==d['project'] and s.story in (900001,900002)
 assert (s.policy,s.workflow)==(d['policy'],d['workflow'])
 f=life(t,n)
 assert f.kind==s.kind and f.workflow_state.state_id=='review'
 assert not f.relationships.blocking and not f.relationships.blocked_by
 draft=load('fixture-draft.json')
 ci=load('ci.json')
 row=(s.repo,pr(d,n)['number'],draft['target'],ci['tested'])
 delivery,=[e for e in events(t,900002) if e.type=='core.delivery.verified']
 fact=DeliveryVerified.model_validate_json(json.dumps(delivery.data))
 proof=read_delivery_proof(blob(t,delivery_proof_path(900002,fact.receipt_digest)),fact)
 assert proof and proof.result.commit==row[3] and proof.review.story==900002 and proof.target.ref==row[2]
 assert proof.review.reviewed.head==ci['head'] and proof.result.tree==ci['tree']
 subject=events(t,n)
 started,=[e for e in subject if e.type=='core.state.changed' and e.data['to']['state_id']=='dev']
 assert ms(started)==s.start and s.start<s.cutoff
 if n==900002:
  assert s.cutoff==ms(delivery) and s.revision==row[3]
  proofs=current=()
 else:
  proofs,current=child(d,t,db)
  assert f.relationships.children==(900002,) and ms(delivery)<=s.cutoff
 retro=Path('root')/Path(story_event_path(n)).parent/'retro'/'rehearsal.md'
 body=retro.read_bytes()
 assert sha(body)==s.evidence
 e=f.estimates['refine']
 estimate=(e.agent_hours,'agent-hours','implementation',e.basis,operations.digest(e.model_dump(mode='json')))
 table,charges=usage(n,s.cutoff)
 opts={k['key']:dict(k['options']) for k in d['fields']}
 accepted=dict(ledger=(row,),delivery=(row[2],None,((*row,True),)),size=e.size,sizes=tuple(opts['size']),estimate=estimate,timing=basis._timing(subject,s),options=(('delivered',opts['disposition']['Delivered']),),charges=charges,series=('reported','USD',8),dependencies=((n,(),(),()),),signers=('Codex-1457',),children=tuple(f.relationships.children),readback=('linked-pr','actual','actual-coverage','disposition','cost','blocked'))
 accepted.update(basis.authored(s,NS(content=body)))
 accepted.update({'agent-cost':table,'native-limit':32,'child-proofs':proofs})
 observed={'merged':((*row,True),),'estimate':estimate,'agent-cost':table,'retrospective':accepted['retrospective'],'child-housekeeping':current}
 assert tip()==t
 return [accepted,observed]
