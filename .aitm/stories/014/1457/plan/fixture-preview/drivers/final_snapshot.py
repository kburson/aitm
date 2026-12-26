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
def snapshot(db):
 t=tip()
 p,c=[life(t,n) for n in (900001,900002)]
 assert list(p.relationships.children)==[900002] and c.relationships.parent==900001
 assert db.execute('select * from links').fetchall()==[(900001,900002)]
 assert c.description.scope=="Read-only opt-in details for one issue. No change to default output or writes."
 e=c.estimates['refine']
 assert (e.size,e.agent_hours,e.priority)==('S',3.5,'P1')
 for v,k,h in [(p,'design','5ae2b548f249b2244a969dd4e1a93f00216514946ec57d03fc3f801a59e97cd4'),(p,'plan','91a7df5c5b27c74485b87d621abb412aa8e24e352752c340a4a3d248e221b719'),(c,'design','4138fdcb7c23a609ab26cfc342dd26474a773dded654a59ac17c8df7521786a5')]:
  doc=v.accepted_documents[k]
  assert sha256(blob(t,doc.path)).hexdigest()==h
 assert p.accepted_documents['plan'].canonical_digest=='9dd4916ca890ee52c1ae6f0b18a38ed18c9860bee34f6b3998e095918d12a0db'
 assert git('rev-parse','records').decode().strip()==t
 rows=db.execute('select claims.id,fingerprint,operation,actor,request,observed from claims join effects using(id) order by effects.rowid').fetchall()
 assert all(db.execute('select count(*) from '+table).fetchone()[0]==len(rows) for table in ['claims','effects'])
 assert db.execute('select number,item,state from issues order by number').fetchall()==[(i,'offline-item-'+str(i),'CLOSED' if (p if i==900001 else c).workflow_state.terminal else 'OPEN') for i in [900001,900002]]
 return [t,p.workflow_state.state_id,c.workflow_state.state_id,len(rows),sha256(json.dumps(rows).encode()).hexdigest()]
