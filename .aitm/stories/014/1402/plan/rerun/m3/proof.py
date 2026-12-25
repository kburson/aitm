"""Run against a private copy of the #1437 records bundle and its original fixture directory."""
import json,sqlite3,subprocess,sys,os
from pathlib import Path
from dataclasses import asdict
from hashlib import sha256
from aitm_github import status_repair as repair,projection_reader as reader
from aitm_core.providers.housekeeping import Hold
from aitm_core.providers.projection_recovery import Binding, Grant
from aitm_github.project import SET
from aitm_github.source import digest
for module in (reader,repair):
 assert Path(module.__file__).resolve().is_relative_to(Path(sys.prefix))
sys.path.append(sys.argv[1])
from test_host import scope
from test_projection_reader import fixture
root=Path(sys.argv[2])
location=Path(sys.argv[3])
phase=sys.argv[4]
tip='3e507f8bf7538b3b36c03f04513341c77f543fb7'
stream='.aitm/stories/000/2/events.jsonl'
path='.aitm/stories/000/2/evidence/housekeeping/status-repair.json'
events_hash='5fe66c794e341129cdbfccaf87260da80879796999ba1d8307390bdf7ea39ac8'
def git(*args,data=None):
 return subprocess.check_output(['git','-C',location/'git',*args],input=data)
def text(*args,**kw):return git(*args,**kw).decode().strip()
def current():return text('rev-parse','refs/heads/proof')
b=Binding.model_validate_json((root/'ack-binding').read_bytes())
assert b.publication==tip and b.issue==2 and b.state=='backlog'
assert text('rev-parse','refs/heads/records')=='5304e95b51a161a103947ea1e9456f2754accb1c'
assert sha256(git('show',tip+':'+stream)).hexdigest()==events_hash
original=sqlite3.connect((root/'ack-board.db').as_uri()+'?mode=ro&immutable=1',uri=True)
rows=[json.loads(v) for v, in original.execute('select val from effects where step<=3 order by step')]
assert rows[0]==dict(project='project',node='N2',item='I2') and rows[2]=={'Status-id':'backlog'}
owner=rows[3]['Owner revision-id']
g=Grant(binding=b,actor=7,repository=42,issue_node="N2",project="project",item="I2",field="Status-id",option="backlog",expires=1800000000)
# Build an independent query response matching the original child coordinates.
_,board=fixture(g)
node=board['data']['node']
node['id']='I2'
node['content'].update(id='N2',number=2)
node['fieldValues']['nodes'][0]['text']=owner
noop=location.name=='correct'
prior=reader.Status('backlog' if noop else 'dev','Backlog' if noop else 'Dev',owner,'2026-12-25T08:00:00Z')
pin=repair.RepairGrant(scope(),g,8,(location/'window').read_text(),events_hash,'dev',prior)
db=sqlite3.connect(location/'server.db')
db.executescript("""
pragma synchronous=FULL;
create table if not exists claims(k text primary key,d text);
create table if not exists sends(payload text);
create table if not exists cell(id integer primary key,option text,name text,version text);
""")
with db:db.execute('insert or ignore into cell values(1,?,?,?)',(prior.option,prior.name,prior.version))
def snapshot():
 return db.execute('select option,name,version from cell where id=1').fetchone()
reads=[]
def read(query,variables):
 assert query.startswith('query ') and 'mutation' not in query and 'updatedAt' in query and variables=={'id':'I2'}
 option,name,version=snapshot()
 reads.append([current(),option,version])
 node['updatedAt']='2026-12-25T08:00:05Z' if phase=='drift' else version
 node['fieldValues']['nodes'][1].update(optionId=option,name=name)
 if phase=='ambiguous':node['fieldValues']['nodes']*=2
 return board
def load(p):
 assert p==pin
 revision=current()
 raw=git('show',revision+':'+stream)
 if revision==tip:return repair.Publication(tip,raw)
 assert text('rev-list','--parents','-1',revision).split()==[revision,tip]
 assert text('diff','--name-only',tip,revision)==path
 return repair.Publication(revision,raw,tip,git('show',revision+':'+path))
def publish(p,evidence):
 assert p==pin and current()==tip
 git('read-tree',tip)
 blob=text('hash-object','-w','--stdin',data=evidence)
 git('update-index','--add','--cacheinfo',f'100644,{blob},{path}')
 revision=text('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit-tree',text('write-tree'),'-p',tip,'-m','Record one isolated Status repair')
 git('update-ref','refs/heads/proof',revision,tip)
def lookup(k):
 row=db.execute('select d from claims where k=?',(k,)).fetchone()
 return row[0] if row else None
def consume(k,v):
 with db:return db.execute('insert or ignore into claims values(?,?)',(k,v)).rowcount==1
def count(t):return db.execute('select count(*) from '+t).fetchone()[0]
def send(payload):
 assert phase=='crash' and count('claims')==1 and not db.in_transaction
 assert payload==dict(query=SET,variables=dict(project='project',item='I2',field='Status-id',value=dict(singleSelectOptionId='backlog')))
 with db:
  db.execute('insert into sends values(?)',(json.dumps(payload),))
  db.execute("update cell set option='backlog',name='Backlog',version='2026-12-25T08:00:01Z' where id=1")
 print(json.dumps(dict(phase=phase,reads=reads,prior=prior.option,after=snapshot(),claims=count("claims"),sends=count("sends"),payload_hash=sha256(json.dumps(payload).encode()).hexdigest(),claim=db.execute("select k,d from claims").fetchone())),flush=True)
 print('committed single Status SET, dropping response',flush=True)
 os._exit(75)
def forbidden(*args):raise AssertionError('receipt path called')
viewer=reader.BacklogReader(scope(),g,8,lambda grant:grant==g and phase!='missing',forbidden,forbidden,read)
writers=[7,9] if phase=='competitor' else [7]
operation=repair.StatusRepair(pin,viewer,load,publish,lambda:7,lambda p:p==pin and writers==[7],consume,lookup,send)
before=current()
print(json.dumps(dict(phase=phase,window=pin.window,pid=os.getpid(),before=before,initial=snapshot(),claims=count("claims"),sends=count("sends"),owner_digest=sha256(owner.encode()).hexdigest())),flush=True)
try:
 result=operation.run()
except Hold:
 assert phase in ('drift','ambiguous','missing','competitor') and current()==before
 outcome='hold'
else:
 assert phase in ('recover','replay','correct')
 assert result.option=='backlog' and result.owner==owner
 assert reads[-1][0]==current()!=tip
 assert phase!='replay' or before==current()
 outcome='verified'
assert count('sends')==count('claims')==int(phase in ('recover','replay'))
print(json.dumps(dict(phase=phase,result=outcome,before=before,after=current(),reads=reads,claims=count('claims'),sends=count('sends'),final=snapshot())))
