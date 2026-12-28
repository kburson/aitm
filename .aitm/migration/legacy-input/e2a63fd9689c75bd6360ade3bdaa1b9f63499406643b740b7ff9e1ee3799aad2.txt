import json,subprocess
from pathlib import Path
from hashlib import sha256
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path
from aitm_core.decomposition import pin_accepted_document
from aitm_core.models.decomposition import PlanEntry
from aitm_core.machine.guards import core_guard
from types import SimpleNamespace as NS

def git(*args):
 return subprocess.check_output(['git','-C','fixture-planning',*args])
def tip():return git("rev-parse","records").decode().strip()
def blob(t,p):return git("show",t+":"+p)
def life(t,n):
 return fold(blob(t,story_event_path(n)).splitlines(keepends=True),core_reducers()).domains['lifecycle']
def authorize(d,op,r,db):
 t=tip()
 n=900001
 a=json.loads(Path("actions.json").read_text())
 if r[0] not in a["permissions"] or op!=a["permissions"][r[0]] or r[1]!=n:return False
 p=life(t,n)
 if p.workflow_state.revision!=d["workflow"] or p.workflow_state.state_id!=a["source"]:return False
 status=next(x for x in d['fields'] if x['key']=='status')
 row=db.execute("select data from facts where item=(select item from issues where number=?) and field=?",(n,status["id"])).fetchone()
 if not row or json.loads(row[0])["optionId"]!=a["status"]:return False
 for role in ("design","plan"):
  doc=p.accepted_documents[role]
  raw=blob(t,doc.path)
  if doc.policy_digest!=d['policy'] or sha256(raw).hexdigest()!=a[role]:return False
  header,_=pin_accepted_document(n,doc,raw)
 if list(header['decomposition'])!=['first']:return False
 entry=PlanEntry.model_validate_json(json.dumps(header['decomposition']['first']))
 if r[0]=='issue-plan-entry':
  if r[2:]!=['first',p.accepted_documents['design'].canonical_digest,doc.canonical_digest,entry.digest]:return False
  if list(p.relationships.children) not in ([],[900002]):return False
 if r[0]=='link-plan-entry' or p.relationships.children:
  if list(p.relationships.children)!=[900002]:return False
  if r[0]=='link-plan-entry' and r[2:]!=[900002]:return False
  c=life(t,900002)
  if c.relationships.parent!=n or c.graduation.source_id!='900001:first' or c.graduation.source_digest!=entry.digest:return False
 return tip()==t
def assess(d):
 t=tip()
 p=life(t,900001)
 paths=[e.path for e in p.accepted_documents.values()]+[story_event_path(num) for num in p.relationships.children]
 import tomllib
 raw=Path("root/aitm-workflow.toml").read_bytes()
 assert sha256(raw).hexdigest()==d.workflow
 state,=[s for s in tomllib.loads(raw.decode())["states"] if s["id"]==p.workflow_state.state_id]
 assert 'core.epic.children-ready' in state['onExit']
 call=NS(identifier='core.epic.children-ready',phase='onExit',story=p,workflow_id=p.workflow_state.workflow_id,workflow_revision=d.workflow,child_ready_state=state["childReadyState"],policy_digest=d.policy,blobs={k:blob(t,k) for k in paths})
 out=core_guard(call,leaf_hours=4,kind_requirements=None,story_exit_guards=None)
 assert t==tip()
 print("readiness",t,p.workflow_state.state_id,list(p.relationships.children),out.status,out.code,out.reason,flush=True)
 return out
