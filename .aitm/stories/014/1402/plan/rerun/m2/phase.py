import os,sys,json,subprocess,sqlite3
from pathlib import Path
from aitm_core.cli import stories
from aitm_github import issuance
from aitm_github.host import Host
from aitm_core.models.config import DeliveryTarget
for mod in (stories,issuance):
 assert Path(mod.__file__).resolve().is_relative_to(Path(sys.prefix))
sys.path.append(sys.argv[1])
from test_host import Exchange,scope
from test_backlog import issue
folder=Path(sys.argv[2])
phase=sys.argv[3]
os.chdir(folder/'root')
for name in ('fixture-planning','fixture-remote'):
 assert subprocess.check_output(['git','remote','get-url',name],text=True).strip()==str(folder/name)
def plan(*args):
 return subprocess.check_output(['git','-C',folder/'fixture-planning',*args],text=True).strip()
def records():
 return plan('ls-tree','-r','--name-only','records').splitlines()
def single(suffix):
 path,=[p for p in records() if p.endswith(suffix)]
 return json.loads(plan('show','records:'+path))
db=sqlite3.connect(folder/'server.db')
db.execute("pragma synchronous=FULL")
db.executescript('''
CREATE TABLE IF NOT EXISTS claims(key TEXT PRIMARY KEY, request TEXT);
CREATE TABLE IF NOT EXISTS requests(pid INTEGER,phase TEXT,path TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS issues(number INTEGER PRIMARY KEY, row TEXT);
CREATE TABLE IF NOT EXISTS reads(pid INTEGER,phase TEXT,path TEXT,visible INTEGER);
''')
def claim(key,request):
 assert single('/claim-1.json')['key']==key.split(':')[1]
 with db:
  return db.execute('insert or ignore into claims values(?,?)',(key,request)).rowcount==1
def server(method,path,data):
 root='repos/'+scope().repository+'/issues'
 if method=='POST':
  assert db.execute("select count(*) from claims").fetchone()==(1,) and not db.in_transaction
  assert path==root
  with db: db.execute('insert into requests values(?,?,?,?)',(os.getpid(),phase,path,json.dumps(data)))
  with db:
   n=db.execute('select count(*) from issues').fetchone()[0]+1
   db.execute('insert into issues values(?,?)',(n,json.dumps(issue(n)|data)))
  print('create persisted, dropping reply',phase,n,flush=True,file=sys.stderr)
  if phase=='crash':os._exit(75)
  raise TimeoutError('lost response')
 assert method=='GET'
 rows=[json.loads(r) for r, in db.execute('select row from issues')]
 if phase=='hidden': rows=[]
 if phase=="duplicate":rows=rows+rows
 if phase=="unrelated":rows=[issue(5)]
 with db: db.execute('insert into reads values(?,?,?,?)',(os.getpid(),phase,path,len(rows)))
 if path==root+'?state=all&per_page=100':return rows
 assert path==root+'/1'
 return rows[0]
ex=Exchange()
ex.handler=server
from aitm_core.cli.app import main
from aitm_core.providers.backlog import GraduationIntent
import contextlib,io
approved=GraduationIntent.model_validate_json((folder/'approved.json').read_bytes())
from aitm_github import pilot_draft
from aitm_core.providers.identity import DispatchClaim, ReservationRecord
from hashlib import sha256
assert Path(pilot_draft.__file__).resolve().is_relative_to(Path(sys.prefix))
ex.repo.update(private=False,visibility="public")
ex.project.update(public=phase!="visibility")
def policy():
 return sha256(b"aitm.policy-selection/v1\0aitm.user.toml\0"+Path("aitm.user.toml").read_bytes()).hexdigest()
def lookup(k):
 row=db.execute("select request from claims where key=?",(k,)).fetchone()
 return row[0] if row else None
def published(g,r,c):
 return g==grant and ReservationRecord.model_validate(single('/reservation.json')).reservation==r and DispatchClaim.model_validate(single('/claim-1.json'))==c
if phase=='foreign':
 approved=approved.model_copy(update={'delivery_target':approved.delivery_target.model_copy(update={'repository':'example/aitm-m2-524-foreign'})})
pin=sha256(b"aitm.policy-selection/v1\0aitm.user.toml\0"+subprocess.check_output(["git","show","HEAD:aitm.user.toml"])).hexdigest()
grant=pilot_draft.PilotGrant(scope(),approved,pin,1800000000)
p=pilot_draft.PilotDraftIssuer(grant,ex,claim,lookup,lambda:1800000000 if phase=='expired' else 1799999999,policy,published)
negative=phase in ('expired','foreign','unrelated','visibility')
before=plan('rev-parse','records')
if phase=='send' or negative:
 args=['--draft',(folder/'draft').read_text(),'--kind','epic','--target','refs/heads/trunk']
else:
 args=['resume',single('/reservation.json')['reservation']['intent']['operation_id']]
sys.argv=['aitm','--json','graduate',*args]
out=io.StringIO()
with contextlib.redirect_stdout(out):
 code=main(draft_issuer=p)
r=json.loads(out.getvalue())
after=plan('rev-parse','records')
counts={k:db.execute('select count(*) from '+k).fetchone()[0] for k in ('claims','requests','issues','reads')}
receipt=dict(phase=phase,pid=os.getpid(),policy=pin,approved_sha256=sha256((folder/'approved.json').read_bytes()).hexdigest(),before=before,after=after,code=code,counts=counts,local=r['local'],publication=r['publication'],issue=r.get('issue'),binding=lookup('draft:'+approved.source.semantic_key))
print(phase,code,r['local'],r['publication'],r.get('issue'),counts,flush=True)
(folder/(phase+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
assert all(counts[k]==int(not negative) for k in ('claims','requests','issues'))
if phase=='recover':
 assert r['issue']==1 and r['local']=='completed' and r['publication']=='verified'
 assert single('/issue.json')['result']['issue']['number']==1
else:
 assert code!=0 and not r.get('issue')
 assert not any(x.endswith(('/issue.json','/owner.json','/graduated.json')) or x.startswith('.aitm/stories/') for x in records())
 if not negative:assert r['local']=='unavailable' and r['publication']=='pending'
 if phase in ('hidden','duplicate'):assert before==after
print(json.dumps(receipt,sort_keys=True))
if phase=='send':assert code==5
if phase=='recover':
 assert code==0 and before!=after
 assert r['pending']==['project-backlog:'+single('/reservation.json')['reservation']['intent']['operation_id']]
 print('published pending',r['pending'])
 assert db.execute('select phase from requests').fetchall()==[('send',)]
 reads=db.execute('select phase,path,visible from reads').fetchall()
 assert [p.split('/')[-1] for step,p,n in reads if step=='recover' and n==1][-2:]==['issues?state=all&per_page=100','1']
 print('reads',reads)
