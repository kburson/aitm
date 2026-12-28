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
import io,contextlib,hashlib
from aitm_core.cli.app import main
from aitm_core.providers.backlog import GraduationIntent
from aitm_core.providers.projection_recovery import Binding,Grant
from aitm_github import projection_reader as pr
assert Path(pr.__file__).resolve().is_relative_to(Path(sys.prefix))
before=plan("rev-parse","records")
op=single("/reservation.json")["reservation"]["intent"]["operation_id"]
approved=GraduationIntent.model_validate_json((folder/"approved.json").read_bytes())
calls=[]
def denied(*args):
 calls.append("forbidden")
 raise AssertionError
issuer=issuance.DraftIssuer(Host(scope(),denied,denied),approved,lambda:True)
captured=[]
class Capture:
 def resolve(self,b):
  captured.append(b)
  return None
def invoke(reader):
 sys.argv=["aitm","--json","graduate","resume",op]
 out=io.StringIO()
 with contextlib.redirect_stdout(out):
  code=main(draft_issuer=issuer,projection_reader=reader)
 r=json.loads(out.getvalue())
 assert code==0 and r['issue']==1 and r['publication']=='verified' and r['operation_id']==op,r
 assert before==plan("rev-parse","records")
 assert 'forbidden' not in calls
 assert r['pending']==([] if phase=='accepted' else ['project-backlog:'+op]),r
 print(phase,r['publication'],r['pending'],calls,flush=True)
 return r
if phase=='capture':
 invoke(Capture())
 b,=captured
 assert b.publication==before and b.issue==1 and b.operation==op and b.state=='backlog'
 assert b.namespace==str(scope().repository_id) and b.repository==scope().repository
 (folder/'binding').write_text(b.model_dump_json())
 sys.exit()
b=Binding.model_validate_json((folder/'binding').read_bytes())
grant=Grant(binding=b,actor=7,repository=42,issue_node="N1",project="project",item="I1",field="Status-id",option="backlog",expires=1800000000)
assert b.namespace==str(grant.repository)==str(scope().repository_id) and b==grant.binding and before==b.publication
def hashed(data):return hashlib.sha256(data).hexdigest()
def stamp():
 return {k:hashed((folder/k).read_bytes()) for k in ('board','receipt','issuer.sig','writer.sig','wrong','wrong.sig','allowed','server.db','binding')}
if phase=='seed':
 from test_projection_reader import fixture
 ack,board=fixture(grant)
 assert board['data']['node']['content']['repository']['visibility']=='PUBLIC'
 (folder/'board').write_text(json.dumps(board))
 for name,body in [('receipt',ack.model_dump_json().encode()),('wrong',ack.model_copy(update={'request_digest':'0'*64}).model_dump_json().encode())]:
  (folder/name).write_bytes(body)
  for actor in (['issuer','writer'] if name=='receipt' else ['issuer']):
   sig=subprocess.check_output(['ssh-keygen','-Y','sign','-n','aitm-1448','-f',folder/actor],input=body)
   (folder/((actor if name=='receipt' else name)+'.sig')).write_bytes(sig)
 print(ack.revision,ack.request_digest)
 sys.exit()
initial=stamp()
def records_for(g):
 assert g==grant
 if phase=='missing':return []
 name='wrong' if phase=='digest' else 'receipt'
 sig={'digest':'wrong','writer':'writer'}.get(phase,'issuer')
 return [((folder/name).read_bytes(),(folder/(sig+'.sig')).read_bytes())]
def authenticate(body,sig):
 signature=folder/({'digest':'wrong','writer':'writer'}.get(phase,'issuer')+'.sig')
 calls.append('verify')
 return sig==signature.read_bytes() and subprocess.run(['ssh-keygen','-Y','verify','-n','aitm-1448','-I','issuer','-f',folder/'allowed','-s',signature],input=body,capture_output=True).returncode==0
def read(query,variables):
 if not (query==pr.QUERY and variables=={'id':'I1'} and query.startswith('query ') and 'mutation' not in query):denied()
 calls.append('query')
 response=json.loads((folder/'board').read_bytes())
 node=response['data']['node']
 if phase=='substituted':node['id']='I2'
 if phase in ('stale','recheck'):node['fieldValues']['nodes'][0]['text']='old'
 if phase=='incomplete':node['fieldValues']['pageInfo']['hasNextPage']=True
 if phase=='self':response['data']['viewer']['databaseId']=grant.actor
 return response
reader=pr.BacklogReader(scope(),grant,8,lambda g:g==grant and plan('rev-parse','records')==g.binding.publication,records_for,authenticate,read)
r=invoke(reader)
assert initial==stamp()
assert calls.count('query')==int(phase not in ('writer','missing','digest'))
if phase=='writer':assert 'verify' in calls
print(json.dumps(dict(phase=phase,publication=r['publication'],tip=before,binding=initial['binding'],pending=bool(r['pending']),exact_pending_checked=True,queries=calls.count('query'),signature_checks=calls.count('verify'),writes=calls.count('forbidden'),evidence_unchanged=True)))
assert r['publication']=='verified' and b.publication==before and b.operation==op
print('signed evidence hashes',json.dumps(initial,sort_keys=True)) if phase=='accepted' else None
